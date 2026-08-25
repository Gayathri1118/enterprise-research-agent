from sqlalchemy.orm import Session

from ..models import (
    ResearchProject,
    ResearchSource,
    ResearchFinding
)

from .autonomous_research import (
    MAX_RESEARCH_ROUNDS,
    MAX_FOLLOWUP_QUERIES,
    MAX_RESULTS_PER_QUERY
)

from .evidence_analyzer import analyze_evidence
from .research_gap_planner import generate_gap_queries
from .fast_source_evaluator import evaluate_source_fast
from .source_search import search_web
from .source_storage import store_sources
from .source_extractor import extract_source_content
from .finding_extractor import extract_findings


def _load_project_findings(
    project_id: int,
    db: Session
) -> list[dict]:
    """
    Load all stored findings for a research project
    in the format required by the evidence analyzer.
    """

    findings = db.query(ResearchFinding).filter(
        ResearchFinding.project_id == project_id
    ).all()

    sources = {
        source.id: source
        for source in db.query(ResearchSource).filter(
            ResearchSource.project_id == project_id
        ).all()
    }

    result = []

    for finding in findings:

        source = sources.get(finding.source_id)

        if not source:
            continue

        result.append({
            "id": finding.id,
            "source_id": source.id,
            "source_title": source.title,
            "url": source.url,
            "claim": finding.claim,
            "evidence": finding.evidence or "",
            "category": finding.category or "other",
            "confidence": finding.confidence or "medium"
        })

    return result


def _store_followup_findings(
    project: ResearchProject,
    source: ResearchSource,
    db: Session
) -> list[dict]:
    """
    Extract findings from a newly discovered source
    and persist only findings that do not already exist
    for that source.

    This makes autonomous finding persistence idempotent.
    """

    if not source.content:
        return []

    findings = extract_findings(
        research_question=project.research_question,
        source_title=source.title,
        source_content=source.content
    )

    created_findings = []

    for finding in findings:

        claim = finding.get(
            "claim",
            ""
        ).strip()

        evidence = finding.get(
            "evidence",
            ""
        ).strip()

        if not claim:
            continue

        category = finding.get(
            "category",
            "other"
        )

        if "|" in category:
            category = category.split("|")[0].strip()

        confidence = finding.get(
            "confidence",
            "medium"
        )

        # Prevent duplicate findings from the same source.
        existing_finding = db.query(
            ResearchFinding
        ).filter(
            ResearchFinding.project_id == project.id,
            ResearchFinding.source_id == source.id,
            ResearchFinding.claim == claim
        ).first()

        if existing_finding:
            continue

        research_finding = ResearchFinding(
            project_id=project.id,
            source_id=source.id,
            claim=claim,
            evidence=evidence,
            category=category,
            confidence=confidence
        )

        db.add(research_finding)
        db.commit()
        db.refresh(research_finding)

        created_findings.append({
            "id": research_finding.id,
            "source_id": research_finding.source_id,
            "source_title": source.title,
            "url": source.url,
            "claim": research_finding.claim,
            "evidence": research_finding.evidence,
            "category": research_finding.category,
            "confidence": research_finding.confidence
        })

    return created_findings

def run_autonomous_research_project(
    project_id: int,
    db: Session
) -> dict:
    """
    Run autonomous research for a stored research project.

    The agent:

    1. loads existing findings
    2. analyzes the evidence
    3. detects evidence gaps
    4. generates targeted follow-up queries
    5. searches the web
    6. evaluates candidate sources
    7. stores accepted sources
    8. extracts their content
    9. extracts and stores new findings
    10. re-analyzes the expanded evidence
    11. repeats until the research rounds are exhausted
        or no meaningful gaps remain
    """

    project = db.query(ResearchProject).filter(
        ResearchProject.id == project_id
    ).first()

    if not project:
        return {
            "error": "Research project not found"
        }

    findings = _load_project_findings(
        project_id=project_id,
        db=db
    )

    if not findings:
        return {
            "error": "No findings found for this research project",
            "details": (
                "Run source extraction and finding extraction "
                "before starting autonomous research."
            )
        }

    research_rounds = []

    for round_number in range(
        1,
        MAX_RESEARCH_ROUNDS + 1
    ):

 # Analyze the current evidence
 
        analysis = analyze_evidence(
            research_question=project.research_question,
            findings=findings
        )

        evidence_gaps = analysis.get(
            "evidence_gaps",
            []
        )

        round_result = {
            "round": round_number,
            "findings_before_round": len(findings),
            "evidence_gaps": evidence_gaps,
            "queries": [],
            "candidate_sources": [],
            "accepted_sources": [],
            "new_findings": []
        }

#Stop if there are no evidence gaps
 
        if not evidence_gaps:
            research_rounds.append(round_result)
            break

#Generate targeted follow-up queries
 
        queries = generate_gap_queries(
            research_question=project.research_question,
            evidence_gaps=evidence_gaps
        )

        queries = queries[
            :MAX_FOLLOWUP_QUERIES
        ]

        round_result["queries"] = queries

# Search and evaluate candidate sources
 
        accepted_source_inputs = []

        for query in queries:

            results = search_web(
                query=query,
                max_results=MAX_RESULTS_PER_QUERY
            )

            # Keep the CPU workload bounded.
            for result in results[:1]:

                candidate = {
                    "query": query,
                    **result
                }

                round_result[
                    "candidate_sources"
                ].append(candidate)

                evaluation = evaluate_source_fast(
                    evidence_gap=evidence_gaps[0].get(
                        "description",
                        ""
                    ),
                    title=result.get(
                        "title",
                        ""
                    ),
                    url=result.get(
                        "url",
                        ""
                    ),
                    snippet=result.get(
                        "snippet",
                        ""
                    )
                )

                if not evaluation["relevant"]:
                    continue

                accepted_source_inputs.append({
                    "query": query,
                    "title": result.get(
                        "title",
                        ""
                    ),
                    "url": result.get(
                        "url",
                        ""
                    ),
                    "snippet": result.get(
                        "snippet",
                        ""
                    ),
                    "source_type": "web",
                    "evaluation": evaluation
                })

#Store accepted sources
 
        sources_for_storage = [
            {
                "title": source["title"],
                "url": source["url"],
                "snippet": source["snippet"]
            }
            for source in accepted_source_inputs
        ]

        stored_sources = store_sources(
            project_id=project.id,
            sources=sources_for_storage,
            db=db
        )

        accepted_by_url = {
            source["url"]: source
            for source in accepted_source_inputs
        }

#Extract content and findings
 
        for source in stored_sources:

            accepted_data = accepted_by_url.get(
                source.url,
                {}
            )

            # Only process sources discovered by this
            # autonomous round.
            if not accepted_data:
                continue

            # If the source already has content, reuse it.
            if not source.content:

                try:
                    content = extract_source_content(
                        source.url
                    )

                    source.content = content

                    db.commit()
                    db.refresh(source)

                except Exception as error:

                    round_result[
                        "accepted_sources"
                    ].append({
                        "id": source.id,
                        "title": source.title,
                        "url": source.url,
                        "status": "content_extraction_failed",
                        "error": str(error)
                    })

                    continue

            try:

                new_findings = _store_followup_findings(
                    project=project,
                    source=source,
                    db=db
                )

            except Exception as error:

                round_result[
                    "accepted_sources"
                ].append({
                    "id": source.id,
                    "title": source.title,
                    "url": source.url,
                    "status": "finding_extraction_failed",
                    "error": str(error)
                })

                continue

            # Record the accepted source.
            round_result[
                "accepted_sources"
            ].append({
                "id": source.id,
                "title": source.title,
                "url": source.url,
                "snippet": source.snippet,
                "status": "processed",
                "evaluation": accepted_data.get(
                    "evaluation",
                    {}
                )
            })

            # Record new findings.
            round_result[
                "new_findings"
            ].extend(new_findings)

            # Add them to the in-memory evidence set
            # so the next round sees them immediately.
            findings.extend(new_findings)

#Record completed round
 
        round_result[
            "findings_after_round"
        ] = len(findings)

        research_rounds.append(
            round_result
        )

#Stop if no new evidence was discovered.
 
        if not round_result["new_findings"]:
            break

    # Final analysis after all autonomous research rounds

    final_analysis = analyze_evidence(
        research_question=project.research_question,
        findings=findings
    )

    return {
        "project_id": project.id,
        "research_question": project.research_question,
        "findings_analyzed": len(findings),
        "research_rounds": research_rounds,
        "final_analysis": final_analysis
    }

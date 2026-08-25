from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import (
    ResearchProject,
    SubQuestion,
    ResearchSource,
    ResearchFinding
)
from ..services.source_search import search_web
from ..services.source_storage import store_sources
from ..services.source_extractor import extract_source_content
from ..services.finding_extractor import extract_findings
from ..services.research_synthesizer import generate_research_analysis
from ..services.evidence_analyzer import analyze_evidence
from ..services.autonomous_research_runner import (
    run_autonomous_research_project
)

router = APIRouter(
    prefix="/research",
    tags=["Research"]
)


@router.post("/")
def create_research(
    title: str,
    research_question: str,
    db: Session = Depends(get_db)
):
    project = ResearchProject(
        title=title,
        research_question=research_question,
        status="created"
    )

    db.add(project)
    db.commit()
    db.refresh(project)

    return {
        "id": project.id,
        "title": project.title,
        "research_question": project.research_question,
        "status": project.status
    }


@router.post("/{project_id}/subquestions")
def create_subquestion(
    project_id: int,
    question: str,
    db: Session = Depends(get_db)
):
    project = db.query(ResearchProject).filter(
        ResearchProject.id == project_id
    ).first()

    if not project:
        return {
            "error": "Research project not found"
        }

    subquestion = SubQuestion(
        project_id=project_id,
        question=question,
        status="pending"
    )

    db.add(subquestion)
    db.commit()
    db.refresh(subquestion)

    return {
        "id": subquestion.id,
        "project_id": subquestion.project_id,
        "question": subquestion.question,
        "status": subquestion.status
    }

@router.get("/{project_id}")
def get_research_project(
    project_id: int,
    db: Session = Depends(get_db)
):
    project = db.query(ResearchProject).filter(
        ResearchProject.id == project_id
    ).first()

    if not project:
        return {
            "error": "Research project not found"
        }

    subquestions = db.query(SubQuestion).filter(
        SubQuestion.project_id == project_id
    ).all()

    return {
        "id": project.id,
        "title": project.title,
        "research_question": project.research_question,
        "status": project.status,
        "created_at": project.created_at,
        "subquestions": [
            {
                "id": question.id,
                "question": question.question,
                "status": question.status,
                "created_at": question.created_at
            }
            for question in subquestions
        ]
    }

@router.post("/{project_id}/generate-questions")
def generate_research_questions(
    project_id: int,
    db: Session = Depends(get_db)
):
    project = db.query(ResearchProject).filter(
        ResearchProject.id == project_id
    ).first()

    if not project:
        return {
            "error": "Research project not found"
        }

    from ..services.question_planner import generate_questions

    questions = generate_questions(project.research_question)

    created_questions = []

    for question in questions:
        subquestion = SubQuestion(
            project_id=project_id,
            question=question,
            status="pending"
        )

        db.add(subquestion)
        db.commit()
        db.refresh(subquestion)

        created_questions.append({
            "id": subquestion.id,
            "project_id": subquestion.project_id,
            "question": subquestion.question,
            "status": subquestion.status
        })

    return {
        "project_id": project_id,
        "research_question": project.research_question,
        "generated_questions": created_questions
    }

@router.post("/{project_id}/search")
def search_research_project(
    project_id: int,
    db: Session = Depends(get_db)
):
    project = db.query(ResearchProject).filter(
        ResearchProject.id == project_id
    ).first()

    if not project:
        return {
            "error": "Research project not found"
        }

    subquestions = db.query(SubQuestion).filter(
        SubQuestion.project_id == project_id
    ).all()

    if not subquestions:
        return {
            "error": "No subquestions found for this research project"
        }

    all_sources = []

    for subquestion in subquestions:
        results = search_web(
            subquestion.question,
            max_results=5
        )

        stored_sources = store_sources(
            project_id=project_id,
            sources=results,
            db=db
        )

        for source in stored_sources:
            all_sources.append({
                "id": source.id,
                "title": source.title,
                "url": source.url,
                "snippet": source.snippet,
                "source_type": source.source_type
            })

    return {
        "project_id": project_id,
        "subquestions_searched": len(subquestions),
        "sources_found": len(all_sources),
        "sources": all_sources
    }

@router.post("/{project_id}/extract-content")
def extract_project_source_content(
    project_id: int,
    db: Session = Depends(get_db)
):
    project = db.query(ResearchProject).filter(
        ResearchProject.id == project_id
    ).first()

    if not project:
        return {
            "error": "Research project not found"
        }

    sources = db.query(ResearchSource).filter(
        ResearchSource.project_id == project_id
    ).all()

    if not sources:
        return {
            "error": "No sources found for this research project"
        }

    extracted_sources = []
    failed_sources = []

    for source in sources:

        if source.content:
            extracted_sources.append({
                "id": source.id,
                "title": source.title,
                "url": source.url,
                "content_length": len(source.content)
            })
            continue

        try:
            content = extract_source_content(source.url)

            source.content = content

            db.commit()
            db.refresh(source)

            extracted_sources.append({
                "id": source.id,
                "title": source.title,
                "url": source.url,
                "content_length": len(content)
            })

        except Exception as error:
            failed_sources.append({
                "id": source.id,
                "title": source.title,
                "url": source.url,
                "error": str(error)
            })

    return {
        "project_id": project_id,
        "total_sources": len(sources),
        "extracted": len(extracted_sources),
        "failed": len(failed_sources),
        "sources": extracted_sources,
        "failed_sources": failed_sources
    }

@router.post("/{project_id}/extract-findings")
def extract_project_findings(
    project_id: int,
    db: Session = Depends(get_db)
):
    project = db.query(ResearchProject).filter(
        ResearchProject.id == project_id
    ).first()

    if not project:
        return {
            "error": "Research project not found"
        }

    sources = db.query(ResearchSource).filter(
        ResearchSource.project_id == project_id
    ).all()

    if not sources:
        return {
            "error": "No sources found for this research project"
        }

    all_findings = []
    failed_sources = []

    for source in sources:

        if not source.content:
            continue

        try:
            findings = extract_findings(
                research_question=project.research_question,
                source_title=source.title,
                source_content=source.content
            )

            for finding in findings:

                category = finding["category"]

                # Normalize multiple categories returned by the LLM.
                if "|" in category:
                    category = category.split("|")[0].strip()

                research_finding = ResearchFinding(
                    project_id=project_id,
                    source_id=source.id,
                    claim=finding["claim"],
                    evidence=finding["evidence"],
                    category=category,
                    confidence=finding["confidence"]
                )

                db.add(research_finding)
                db.commit()
                db.refresh(research_finding)

                all_findings.append({
                    "id": research_finding.id,
                    "source_id": research_finding.source_id,
                    "claim": research_finding.claim,
                    "evidence": research_finding.evidence,
                    "category": research_finding.category,
                    "confidence": research_finding.confidence
                })

        except Exception as error:
            failed_sources.append({
                "source_id": source.id,
                "title": source.title,
                "error": str(error)
            })

    return {
        "project_id": project_id,
        "findings_extracted": len(all_findings),
        "failed_sources": len(failed_sources),
        "findings": all_findings,
        "failed": failed_sources
    }

@router.post("/{project_id}/sources/{source_id}/extract-findings")
def extract_source_findings(
    project_id: int,
    source_id: int,
    db: Session = Depends(get_db)
):
    project = db.query(ResearchProject).filter(
        ResearchProject.id == project_id
    ).first()

    if not project:
        return {
            "error": "Research project not found"
        }

    source = db.query(ResearchSource).filter(
        ResearchSource.id == source_id,
        ResearchSource.project_id == project_id
    ).first()

    if not source:
        return {
            "error": "Research source not found"
        }

    if not source.content:
        return {
            "error": "Source has no extracted content"
        }

    try:
        # Remove previous findings for this source.
        db.query(ResearchFinding).filter(
            ResearchFinding.project_id == project_id,
            ResearchFinding.source_id == source_id
        ).delete(
            synchronize_session=False
        )

        db.commit()

        # Generate fresh findings.
        findings = extract_findings(
            research_question=project.research_question,
            source_title=source.title,
            source_content=source.content
        )

        created_findings = []

        for finding in findings:

            category = finding["category"]

            if "|" in category:
                category = category.split("|")[0].strip()

            research_finding = ResearchFinding(
                project_id=project_id,
                source_id=source.id,
                claim=finding["claim"],
                evidence=finding["evidence"],
                category=category,
                confidence=finding["confidence"]
            )

            db.add(research_finding)
            db.commit()
            db.refresh(research_finding)

            created_findings.append({
                "id": research_finding.id,
                "source_id": research_finding.source_id,
                "claim": research_finding.claim,
                "evidence": research_finding.evidence,
                "category": research_finding.category,
                "confidence": research_finding.confidence
            })

        return {
            "project_id": project_id,
            "source_id": source_id,
            "source_title": source.title,
            "findings_extracted": len(created_findings),
            "findings": created_findings
        }

    except Exception as error:
        db.rollback()

        return {
            "error": "Finding extraction failed",
            "details": str(error)
        }

@router.post("/{project_id}/analyze")
def analyze_research_project(
    project_id: int,
    db: Session = Depends(get_db)
):
    """Generate a project-level analysis from its stored source findings."""
    project = db.query(ResearchProject).filter(
        ResearchProject.id == project_id
    ).first()

    if not project:
        return {"error": "Research project not found"}

    findings = db.query(ResearchFinding).filter(
        ResearchFinding.project_id == project_id
    ).all()

    if not findings:
        return {
            "error": "No findings found for this research project",
            "details": "Extract source findings before requesting analysis."
        }

    sources = {
        source.id: source
        for source in db.query(ResearchSource).filter(
            ResearchSource.project_id == project_id
        ).all()
    }
    analysis_findings = []

    for finding in findings:
        source = sources.get(finding.source_id)
        if not source:
            continue
        analysis_findings.append({
            "source_id": source.id,
            "source_title": source.title,
            "url": source.url,
            "claim": finding.claim,
            "evidence": finding.evidence or "",
            "category": finding.category or "other",
            "confidence": finding.confidence or "medium"
        })

    if not analysis_findings:
        return {"error": "No source-backed findings found for this research project"}

    try:
        analysis = generate_research_analysis(
            research_question=project.research_question,
            findings=analysis_findings
        )
    except ValueError as error:
        return {"error": "Research analysis failed", "details": str(error)}

    cited_source_ids = {
        item["source_id"] for item in analysis["important_evidence"]
    }
    response_sources = [
        {
            "id": source.id,
            "title": source.title,
            "url": source.url,
            "snippet": source.snippet
        }
        for source_id, source in sources.items()
        if source_id in cited_source_ids
    ]

    return {
        "project_id": project.id,
        "research_question": project.research_question,
        **analysis,
        "sources": response_sources
    }

@router.post("/{project_id}/evidence-analysis")
def analyze_project_evidence(
    project_id: int,
    db: Session = Depends(get_db)
):
    project = db.query(ResearchProject).filter(
        ResearchProject.id == project_id
    ).first()

    if not project:
        return {
            "error": "Research project not found"
        }

    findings = db.query(ResearchFinding).filter(
        ResearchFinding.project_id == project_id
    ).all()

    if not findings:
        return {
            "error": "No findings found for this research project"
        }

    sources = {
        source.id: source
        for source in db.query(ResearchSource).filter(
            ResearchSource.project_id == project_id
        ).all()
    }

    analysis_findings = []

    for finding in findings:

        source = sources.get(finding.source_id)

        if not source:
            continue

        analysis_findings.append({
            "id": finding.id,
            "source_id": source.id,
            "source_title": source.title,
            "claim": finding.claim,
            "evidence": finding.evidence or "",
            "category": finding.category or "other",
            "confidence": finding.confidence or "medium"
        })

    if not analysis_findings:
        return {
            "error": "No source-backed findings found"
        }

    try:
        analysis = analyze_evidence(
            research_question=project.research_question,
            findings=analysis_findings
        )

    except ValueError as error:
        return {
            "error": "Evidence analysis failed",
            "details": str(error)
        }

    return {
        "project_id": project.id,
        "research_question": project.research_question,
        "findings_analyzed": len(analysis_findings),
        **analysis
    }

@router.post("/{project_id}/extract-findings-batch")
def extract_project_findings_batch(
    project_id: int,
    db: Session = Depends(get_db)
):
    project = db.query(ResearchProject).filter(
        ResearchProject.id == project_id
    ).first()

    if not project:
        return {
            "error": "Research project not found"
        }

    sources = db.query(ResearchSource).filter(
        ResearchSource.project_id == project_id,
        ResearchSource.content.isnot(None)
    ).all()

    if not sources:
        return {
            "error": "No sources with extracted content found"
        }

    processed_sources = []
    failed_sources = []
    total_findings = 0

    for source in sources:

        try:
            # Remove previous findings for this source.
            db.query(ResearchFinding).filter(
                ResearchFinding.project_id == project_id,
                ResearchFinding.source_id == source.id
            ).delete(
                synchronize_session=False
            )

            db.commit()

            findings = extract_findings(
                research_question=project.research_question,
                source_title=source.title,
                source_content=source.content
            )

            source_findings = []

            for finding in findings:

                category = finding["category"]

                if "|" in category:
                    category = category.split("|")[0].strip()

                research_finding = ResearchFinding(
                    project_id=project_id,
                    source_id=source.id,
                    claim=finding["claim"],
                    evidence=finding["evidence"],
                    category=category,
                    confidence=finding["confidence"]
                )

                db.add(research_finding)
                db.commit()
                db.refresh(research_finding)

                source_findings.append({
                    "id": research_finding.id,
                    "source_id": research_finding.source_id,
                    "claim": research_finding.claim,
                    "evidence": research_finding.evidence,
                    "category": research_finding.category,
                    "confidence": research_finding.confidence
                })

            total_findings += len(source_findings)

            processed_sources.append({
                "source_id": source.id,
                "title": source.title,
                "findings_extracted": len(source_findings),
                "findings": source_findings
            })

        except Exception as error:

            db.rollback()

            failed_sources.append({
                "source_id": source.id,
                "title": source.title,
                "error": str(error)
            })

    return {
        "project_id": project_id,
        "sources_available": len(sources),
        "sources_processed": len(processed_sources),
        "sources_failed": len(failed_sources),
        "findings_extracted": total_findings,
        "processed_sources": processed_sources,
        "failed_sources": failed_sources
    }

@router.post("/{project_id}/autonomous-research")
def run_project_autonomous_research(
    project_id: int,
    db: Session = Depends(get_db)
):
    """
    Run autonomous evidence-driven research for a project.

    The agent:
    1. analyzes existing findings
    2. detects evidence gaps
    3. generates targeted queries
    4. searches for new sources
    5. evaluates candidates
    6. stores accepted sources
    7. extracts source content
    8. extracts new findings
    9. repeats the research process
    10. returns the final evidence analysis
    """

    result = run_autonomous_research_project(
        project_id=project_id,
        db=db
    )

    return result
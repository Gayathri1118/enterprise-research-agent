from .evidence_analyzer import analyze_evidence
from .research_gap_planner import generate_gap_queries
from .fast_source_evaluator import evaluate_source_fast
from .source_search import search_web


MAX_RESEARCH_ROUNDS = 2
MAX_FOLLOWUP_QUERIES = 2
MAX_RESULTS_PER_QUERY = 3


def run_autonomous_research(
    research_question: str,
    initial_findings: list[dict]
) -> dict:
    """
    Run an autonomous research loop.

    The agent:
    1. analyzes current evidence
    2. identifies evidence gaps
    3. generates targeted queries
    4. searches for additional sources
    5. evaluates candidate sources
    6. returns accepted follow-up sources

    Database persistence and content extraction are handled
    by the API layer.
    """

    findings = list(initial_findings)
    research_rounds = []

    for round_number in range(1, MAX_RESEARCH_ROUNDS + 1):

        analysis = analyze_evidence(
            research_question=research_question,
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
            "accepted_sources": []
        }

        if not evidence_gaps:
            research_rounds.append(round_result)
            break

        queries = generate_gap_queries(
            research_question=research_question,
            evidence_gaps=evidence_gaps
        )

        queries = queries[:MAX_FOLLOWUP_QUERIES]

        round_result["queries"] = queries

        for query in queries:

            results = search_web(
                query=query,
                max_results=MAX_RESULTS_PER_QUERY
            )

            # Evaluate only the first candidate from each query.
            # This keeps local CPU inference manageable while still
            # giving the agent multiple independent search paths.

            for result in results[:1]:

                round_result["candidate_sources"].append({
                    "query": query,
                    **result
                })

                evaluation = evaluate_source_fast(
                    evidence_gap=evidence_gaps[0].get(
                        "description",
                        ""
                    ),
                    title=result.get("title", ""),
                    url=result.get("url", ""),
                    snippet=result.get("snippet", "")
                )

                if not evaluation["relevant"]:
                    continue

                round_result["accepted_sources"].append({
                    "query": query,
                    "title": result.get("title", ""),
                    "url": result.get("url", ""),
                    "snippet": result.get("snippet", ""),
                    "evaluation": evaluation
                })

        # Add the completed round only once,
        # after all follow-up queries have been processed.
        research_rounds.append(round_result)

        # We deliberately stop here.
        #
        # The API layer will later:
        # 1. store accepted sources
        # 2. extract their content
        # 3. extract findings
        # 4. call this loop again with the new findings.
        #
        # This keeps the orchestration layer independent from
        # database implementation details.

        break

    final_analysis = analyze_evidence(
        research_question=research_question,
        findings=findings
    )

    return {
        "research_question": research_question,
        "findings_analyzed": len(findings),
        "research_rounds": research_rounds,
        "final_analysis": final_analysis
    }
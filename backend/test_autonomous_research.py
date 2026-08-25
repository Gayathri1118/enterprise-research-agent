from app.services.autonomous_research import run_autonomous_research


findings = [
    {
        "id": 1,
        "source_id": 61,
        "source_title": "Shopify",
        "claim": "AI improves retail revenue",
        "evidence": (
            "87% of retailers report that AI has had "
            "a positive impact on revenue."
        ),
        "category": "business_impact",
        "confidence": "high"
    },
    {
        "id": 36,
        "source_id": 77,
        "source_title": "Turing",
        "claim": "AI is used for real-time inventory management",
        "evidence": (
            "Retailers are using AI to automate inventory "
            "decisions based on real-time conditions."
        ),
        "category": "technology",
        "confidence": "high"
    },
    {
        "id": 37,
        "source_id": 77,
        "source_title": "Turing",
        "claim": "AI helps retailers reduce shrinkage",
        "evidence": (
            "AI-powered loss prevention solutions are helping "
            "retailers deploy intelligent surveillance."
        ),
        "category": "business_impact",
        "confidence": "high"
    }
]


result = run_autonomous_research(
    research_question="How is AI transforming retail operations?",
    initial_findings=findings
)


print("\n=== AUTONOMOUS RESEARCH ===")

print(
    "Findings analyzed:",
    result["findings_analyzed"]
)

for research_round in result["research_rounds"]:

    print(
        f"\n--- Round {research_round['round']} ---"
    )

    print(
        "Evidence gaps:",
        research_round["evidence_gaps"]
    )

    print(
        "Queries:"
    )

    for query in research_round["queries"]:
        print(f"  - {query}")

    print(
        "Candidates:",
        len(research_round["candidate_sources"])
    )

    print(
        "Accepted:",
        len(research_round["accepted_sources"])
    )

print("\n=== FINAL ANALYSIS ===")

print(
    result["final_analysis"]
)
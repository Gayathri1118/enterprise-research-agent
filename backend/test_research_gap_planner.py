from app.services.research_gap_planner import generate_gap_queries


evidence_gaps = [
    {
        "topic": "AI for real-time fraud detection in physical retail",
        "description": (
            "Only one source mentions this, and the evidence "
            "is not detailed."
        )
    }
]


queries = generate_gap_queries(
    research_question="How is AI transforming retail operations?",
    evidence_gaps=evidence_gaps
)


print("\n=== TARGETED RESEARCH QUERIES ===")

for index, query in enumerate(queries, start=1):
    print(f"{index}. {query}")
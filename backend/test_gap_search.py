from app.services.research_gap_planner import generate_gap_queries
from app.services.source_search import search_web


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

print("\n=== GENERATED FOLLOW-UP QUERIES ===")

for index, query in enumerate(queries, start=1):
    print(f"\nQuery {index}: {query}")

    results = search_web(
        query=query,
        max_results=3
    )

    print(f"Results found: {len(results)}")

    for result in results:
        print(f"\nTitle: {result['title']}")
        print(f"URL: {result['url']}")
        print(f"Snippet: {result['snippet'][:300]}")
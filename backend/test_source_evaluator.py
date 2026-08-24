from app.services.source_evaluator import evaluate_source


research_question = "How is AI transforming retail operations?"

evidence_gap = (
    "AI for real-time fraud detection in physical retail. "
    "Current evidence is limited."
)


sources = [
    {
        "title": "AI in Retail: Advanced Technologies for Fraud and Loss Prevention",
        "url": "https://www.ijsat.org/papers/2025/1/2912.pdf",
        "snippet": (
            "AI-based fraud prevention technologies have experienced "
            "improvements in detection accuracy and reductions in false positives."
        )
    },
    {
        "title": "Revolutionizing Brick-and-Mortar Retail with AI",
        "url": "https://freedium-mirror.cfd/example",
        "snippet": (
            "AI can improve inventory management and transform "
            "brick-and-mortar retail."
        )
    }
]


for source in sources:

    print("\n===================================")
    print(source["title"])
    print("===================================")

    result = evaluate_source(
        research_question=research_question,
        evidence_gap=evidence_gap,
        title=source["title"],
        url=source["url"],
        snippet=source["snippet"]
    )

    print(result)
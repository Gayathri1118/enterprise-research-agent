from app.services.evidence_analyzer import analyze_evidence


findings = [
    {
        "id": 1,
        "source_id": 61,
        "source_title": "Shopify",
        "claim": "AI improves retail revenue",
        "evidence": "87% of retailers report a positive impact on revenue due to AI.",
        "category": "business_impact",
        "confidence": "high"
    },
    {
        "id": 14,
        "source_id": 65,
        "source_title": "Retail Matchmaker",
        "claim": "AI improves inventory accuracy",
        "evidence": "AI-powered integrations predict customer demand and optimize order routing.",
        "category": "business_impact",
        "confidence": "high"
    },
    {
        "id": 22,
        "source_id": 70,
        "source_title": "American Public University",
        "claim": "AI is used for retail customer service",
        "evidence": "Retail companies are leveraging AI within sales, marketing and customer-facing activities.",
        "category": "technology",
        "confidence": "high"
    },
    {
        "id": 36,
        "source_id": 77,
        "source_title": "Turing",
        "claim": "AI is used for real-time inventory management",
        "evidence": "Retailers use AI to automate inventory decisions based on real-time conditions.",
        "category": "technology",
        "confidence": "high"
    }
]


analysis = analyze_evidence(
    research_question="How is AI transforming retail operations?",
    findings=findings
)


print("\n=== AGREEMENTS ===")

for item in analysis["agreements"]:
    print(item)


print("\n=== CONTRADICTIONS ===")

for item in analysis["contradictions"]:
    print(item)


print("\n=== EVIDENCE GAPS ===")

for item in analysis["evidence_gaps"]:
    print(item)


print("\n=== MAJOR THEMES ===")

for item in analysis["major_themes"]:
    print(item)
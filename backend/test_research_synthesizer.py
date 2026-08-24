from unittest.mock import patch

from app.services.research_synthesizer import generate_research_analysis


FINDINGS = [
    {
        "source_id": 7,
        "source_title": "Retail AI report",
        "url": "https://example.com/retail-ai",
        "claim": "AI can automate inventory decisions.",
        "evidence": "The report describes AI-assisted inventory planning.",
        "category": "business_impact",
        "confidence": "high",
    }
]


@patch("app.services.research_synthesizer.generate_text")
def test_generates_clean_structured_analysis(mock_generate_text):
    mock_generate_text.return_value = """{
        "summary": "AI can assist retail inventory decisions.",
        "key_findings": ["Inventory decisions can be automated."],
        "important_evidence": [
            {"claim": "AI can automate inventory decisions.", "source_id": 7},
            {"claim": "Unsupported source should be removed.", "source_id": 99}
        ],
        "potential_insights": ["Retailers can prioritize inventory use cases."],
        "limitations_gaps": ["The evidence comes from one source."]
    }"""

    analysis = generate_research_analysis("How is AI used in retail?", FINDINGS)

    assert analysis["summary"] == "AI can assist retail inventory decisions."
    assert analysis["important_evidence"] == [
        {"claim": "AI can automate inventory decisions.", "source_id": 7}
    ]

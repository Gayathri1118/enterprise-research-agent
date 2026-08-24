import json

from .llm_service import generate_text


def generate_research_analysis(
    research_question: str,
    findings: list[dict],
) -> dict:
    """Turn stored, source-backed findings into a concise research analysis."""
    evidence_context = "\n\n".join(
        (
            f"Source ID: {finding['source_id']}\n"
            f"Source title: {finding['source_title']}\n"
            f"URL: {finding['url']}\n"
            f"Category: {finding['category']}\n"
            f"Claim: {finding['claim']}\n"
            f"Evidence: {finding['evidence']}\n"
            f"Confidence: {finding['confidence']}"
        )
        for finding in findings
    )[:12000]

    prompt = f"""
You are an enterprise research analyst.

Research question:
"{research_question}"

Use only the source-backed findings below to answer the research question.
Do not invent facts, sources, statistics, or certainty.

Findings:
{evidence_context}

Return ONLY valid JSON in exactly this format:
{{
  "summary": "Concise answer to the research question",
  "key_findings": ["Finding 1", "Finding 2"],
  "important_evidence": [
    {{"claim": "Evidence-backed claim", "source_id": 1}}
  ],
  "potential_insights": ["Insight based on the findings"],
  "limitations_gaps": ["Limitation or evidence gap"]
}}

Rules:
- Include 3 to 6 key findings when the evidence supports them.
- Each important_evidence source_id must match a supplied Source ID.
- State uncertainty and gaps plainly.
- Do not include markdown or text outside the JSON.
"""

    response = generate_text(prompt)

    try:
        data = json.loads(response)
    except json.JSONDecodeError as error:
        raise ValueError(
            f"LLM returned an invalid research analysis format: {response}"
        ) from error

    if not isinstance(data, dict):
        raise ValueError("LLM research analysis must be a JSON object")

    def text_value(value: object, default: str = "") -> str:
        return value.strip() if isinstance(value, str) else default

    def text_list(value: object) -> list[str]:
        if not isinstance(value, list):
            return []
        return [item.strip() for item in value if isinstance(item, str) and item.strip()]

    valid_source_ids = {finding["source_id"] for finding in findings}
    important_evidence = []
    raw_evidence = data.get("important_evidence", [])
    if isinstance(raw_evidence, list):
        for item in raw_evidence:
            if not isinstance(item, dict):
                continue
            claim = text_value(item.get("claim"))
            source_id = item.get("source_id")
            if claim and source_id in valid_source_ids:
                important_evidence.append({"claim": claim, "source_id": source_id})

    return {
        "summary": text_value(data.get("summary")),
        "key_findings": text_list(data.get("key_findings")),
        "important_evidence": important_evidence,
        "potential_insights": text_list(data.get("potential_insights")),
        "limitations_gaps": text_list(data.get("limitations_gaps")),
    }

import json

from .llm_service import generate_text


ALLOWED_CATEGORIES = {
    "technology",
    "business_impact",
    "benefit",
    "risk",
    "future_trend",
    "other"
}

ALLOWED_CONFIDENCE = {
    "high",
    "medium",
    "low"
}


def extract_findings(
    research_question: str,
    source_title: str,
    source_content: str
) -> list[dict]:
    """
    Extract structured, evidence-backed research findings from a source.
    """

    # Keep the prompt size manageable for the local model.
    content = source_content[:4000]

    prompt = f"""
You are an enterprise research evidence extraction agent.

Your job is to extract claims ONLY when the supplied source content
directly supports them.

Main research question:
"{research_question}"

Source title:
"{source_title}"

Source content:
{content}

Return ONLY valid JSON in exactly this format:

{{
    "findings": [
        {{
            "claim": "A concise factual claim supported by the source",
            "evidence": "The actual supporting statement or passage from the source",
            "category": "technology|business_impact|benefit|risk|future_trend|other",
            "confidence": "high|medium|low"
        }}
    ]
}}

STRICT EVIDENCE RULES:

1. Every claim MUST be directly supported by the source content.
2. The evidence field MUST contain the actual supporting information
   found in the source content.
3. Evidence must include the relevant fact, number, result, example,
   statement, or observation that supports the claim.
4. NEVER use citation-only phrases as evidence.
5. NEVER use:
   - "According to this article"
   - "According to a report"
   - "According to Nvidia"
   - "The article states"
   - "The source mentions"
   unless the phrase is accompanied by the actual supporting fact.
6. If the source says:
   "87% of retailers reported a positive impact on revenue"
   then the evidence should contain that fact.
7. Do NOT invent missing evidence.
8. If a claim cannot be supported by the supplied source content,
   do not include that finding.
9. Prefer precise evidence containing numbers or concrete statements
   when available.
10. The evidence must be understandable without needing to open
    another source.

FINDING RULES:

- Extract between 1 and 3 findings.
- Each finding must contain one specific claim.
- Keep claims under 20 words.
- Keep evidence under 40 words.
- category must be exactly ONE of:
  technology, business_impact, benefit, risk, future_trend, other
- confidence must be exactly ONE of:
  high, medium, low
- Do not include markdown.
- Do not include explanations outside the JSON.
"""

    response = generate_text(prompt)

    try:
        data = json.loads(response)

        findings = data.get("findings", [])

        if not isinstance(findings, list):
            raise ValueError("Findings must be a list")

        cleaned_findings = []

        for finding in findings:
            if not isinstance(finding, dict):
                continue

            claim = finding.get("claim", "")
            evidence = finding.get("evidence", "")
            category = finding.get("category", "other")
            confidence = finding.get("confidence", "medium")

            if not isinstance(claim, str) or not claim.strip():
                continue

            if not isinstance(evidence, str) or not evidence.strip():
                continue

            claim = claim.strip()
            evidence = evidence.strip()

            # Reject citation-only evidence.
            weak_evidence = {
                "according to this article",
                "according to the article",
                "according to this source",
                "according to the source",
                "according to a report",
                "according to nvidia",
                "the article states",
                "the source mentions"
            }

            normalized_evidence = evidence.lower().rstrip(".")

            if normalized_evidence in weak_evidence:
                continue

            # Normalize category.
            if isinstance(category, str) and "|" in category:
                category = category.split("|")[0].strip()

            if category not in ALLOWED_CATEGORIES:
                category = "other"

            # Normalize confidence.
            if confidence not in ALLOWED_CONFIDENCE:
                confidence = "medium"

            cleaned_findings.append({
                "claim": claim,
                "evidence": evidence,
                "category": category,
                "confidence": confidence
            })

        # Keep the result bounded even if the model ignores the instruction.
        return cleaned_findings[:3]

    except (json.JSONDecodeError, ValueError) as error:
        raise ValueError(
            f"LLM returned invalid finding format: {response}"
        ) from error
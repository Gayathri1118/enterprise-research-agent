import json

from .llm_service import generate_text


def analyze_evidence(
    research_question: str,
    findings: list[dict]
) -> dict:
    """
    Analyze research findings across multiple sources.

    Identifies:
    - agreements
    - contradictions
    - evidence gaps
    - major themes
    """

    if not findings:
        raise ValueError("No findings supplied for evidence analysis")

    # Keep the prompt manageable for the local model.
    findings_text = json.dumps(
        findings,
        ensure_ascii=False,
        indent=2
    )

    prompt = f"""
You are an enterprise evidence analysis agent.

Main research question:
"{research_question}"

Below are findings extracted from multiple independent sources:

{findings_text}

Analyze these findings ACROSS sources.

Your job is NOT to summarize each finding individually.

Identify:

1. AGREEMENTS
   Find topics where multiple independent sources support
   the same conclusion.

2. CONTRADICTIONS
   Find cases where sources make materially different or
   opposing claims about the same topic.

3. EVIDENCE GAPS
   Identify important aspects of the research question that
   are poorly supported, missing, or supported by only one
   weak source.

4. MAJOR THEMES
   Identify the most important recurring themes across the findings.

Return ONLY valid JSON in exactly this format:

{{
    "agreements": [
        {{
            "topic": "Short topic name",
            "finding_ids": [1, 2],
            "summary": "What the sources agree on"
        }}
    ],
    "contradictions": [
        {{
            "topic": "Short topic name",
            "finding_ids": [3, 7],
            "summary": "How the findings differ or conflict"
        }}
    ],
    "evidence_gaps": [
        {{
            "topic": "Missing or weakly supported topic",
            "description": "Why the available evidence is insufficient"
        }}
    ],
    "major_themes": [
        {{
            "theme": "Theme name",
            "finding_ids": [1, 4, 8],
            "summary": "What the findings collectively indicate"
        }}
    ]
}}

STRICT RULES:

- Only use information present in the supplied findings.
- Do not invent facts.
- Do not invent source IDs or finding IDs.
- finding_ids must refer to IDs present in the supplied findings.
- An agreement should normally be supported by findings from
  multiple different sources.
- Do not call two differently worded claims contradictory unless
  they actually conflict.
- If there are no genuine contradictions, return an empty list.
- Evidence gaps should describe missing or weak evidence, not
  invent an answer to the gap.
- Keep summaries concise.
- Return valid JSON only.
- Do not include markdown.
- Do not include explanations outside the JSON.
"""

    response = generate_text(prompt)

    try:
        data = json.loads(response)

    except json.JSONDecodeError as error:
        raise ValueError(
            f"LLM returned invalid evidence analysis: {response}"
        ) from error

    if not isinstance(data, dict):
        raise ValueError("Evidence analysis must be a JSON object")

    return {
        "agreements": (
            data.get("agreements", [])
            if isinstance(data.get("agreements", []), list)
            else []
        ),
        "contradictions": (
            data.get("contradictions", [])
            if isinstance(data.get("contradictions", []), list)
            else []
        ),
        "evidence_gaps": (
            data.get("evidence_gaps", [])
            if isinstance(data.get("evidence_gaps", []), list)
            else []
        ),
        "major_themes": (
            data.get("major_themes", [])
            if isinstance(data.get("major_themes", []), list)
            else []
        )
    }
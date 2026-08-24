import json

from .llm_service import generate_text


def evaluate_source(
    research_question: str,
    evidence_gap: str,
    title: str,
    url: str,
    snippet: str
) -> dict:
    """
    Evaluate whether a candidate source is useful for
    filling an identified research gap.
    """

    prompt = f"""
You are an enterprise research source evaluation agent.

Main research question:
"{research_question}"

Evidence gap:
"{evidence_gap}"

Candidate source:

Title:
"{title}"

URL:
"{url}"

Search snippet:
"{snippet}"

Evaluate this source specifically for the evidence gap.

Return ONLY valid JSON:

{{
    "relevant": true,
    "relevance_score": 0.0,
    "credibility": "high|medium|low",
    "usefulness": "high|medium|low",
    "reason": "Short explanation"
}}

RELEVANCE RULES:

- relevance_score must be between 0.0 and 1.0.
- 0.8 to 1.0 means the source directly addresses the
  specific evidence gap.
- 0.5 to 0.79 means the source is related but does not
  directly address the specific evidence gap.
- Below 0.5 means the source does not sufficiently address
  the evidence gap.
- relevant MUST be true only when relevance_score >= 0.8.
- A source about the same broad industry is NOT necessarily relevant.
- A source must provide evidence about the specific missing topic.

Example:

Evidence gap:
"AI for real-time fraud detection in physical retail"

Source about:
"AI inventory management in retail"

Correct evaluation:

{{
    "relevant": false,
    "relevance_score": 0.3,
    ...
}}

Do not mark a source relevant merely because it discusses
AI and retail.

CREDIBILITY RULES:

- Academic papers, universities, government sources,
  established research organizations, and recognized industry
  reports can receive higher credibility.
- Generic promotional content should generally receive lower
  credibility.
- Do not claim that a source is authoritative unless the
  supplied information supports that conclusion.

OTHER RULES:

- Do not invent facts.
- Keep the reason under 30 words.
- Return valid JSON only.
"""

    response = generate_text(prompt)

    try:
        data = json.loads(response)

    except json.JSONDecodeError as error:
        raise ValueError(
            f"LLM returned invalid source evaluation: {response}"
        ) from error

    try:
        relevance_score = float(
            data.get("relevance_score", 0.0)
        )
    except (TypeError, ValueError):
        relevance_score = 0.0

    # Keep the score inside the expected range.
    relevance_score = max(
        0.0,
        min(1.0, relevance_score)
    )

    # Deterministic enforcement.
    # We do NOT blindly trust the LLM's "relevant" field.
    relevant = relevance_score >= 0.8

    credibility = data.get(
        "credibility",
        "low"
    )

    if credibility not in {"high", "medium", "low"}:
        credibility = "low"

    usefulness = data.get(
        "usefulness",
        "low"
    )

    if usefulness not in {"high", "medium", "low"}:
        usefulness = "low"

    reason = data.get("reason", "")

    if not isinstance(reason, str):
        reason = ""

    return {
        "relevant": relevant,
        "relevance_score": relevance_score,
        "credibility": credibility,
        "usefulness": usefulness,
        "reason": reason.strip()
    }
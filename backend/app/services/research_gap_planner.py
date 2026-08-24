import json

from .llm_service import generate_text


def generate_gap_queries(
    research_question: str,
    evidence_gaps: list[dict]
) -> list[str]:
    """
    Generate targeted web-search queries for identified evidence gaps.
    """

    if not evidence_gaps:
        return []

    gaps_text = json.dumps(
        evidence_gaps,
        ensure_ascii=False,
        indent=2
    )

    prompt = f"""
You are an autonomous enterprise research planning agent.

Main research question:
"{research_question}"

The current research produced these evidence gaps:

{gaps_text}

Generate targeted web-search queries that would help fill
these evidence gaps.

Rules:

- Generate at most 3 queries.
- Each query must directly address an identified evidence gap.
- Queries must be specific enough for a web search engine.
- Prefer queries that find credible evidence, statistics,
  industry reports, academic research, or enterprise case studies.
- Do not repeat the original research question.
- Do not invent facts.
- Return ONLY valid JSON.

Format:

{{
    "queries": [
        "targeted search query 1",
        "targeted search query 2"
    ]
}}
"""

    response = generate_text(prompt)

    try:
        data = json.loads(response)

        queries = data.get("queries", [])

        if not isinstance(queries, list):
            raise ValueError("Queries must be a list")

        cleaned_queries = []

        for query in queries:
            if not isinstance(query, str):
                continue

            query = query.strip()

            if query:
                cleaned_queries.append(query)

        return cleaned_queries[:3]

    except json.JSONDecodeError as error:
        raise ValueError(
            f"LLM returned invalid research queries: {response}"
        ) from error
from urllib.parse import urlparse

# Minimum score required for autonomous source acceptance.
MIN_RELEVANCE_SCORE = 0.50

# Score at which a source is considered highly useful.
HIGH_USEFULNESS_SCORE = 0.70


def evaluate_source_fast(
    evidence_gap: str,
    title: str,
    url: str,
    snippet: str
) -> dict:
    """
    Fast deterministic source evaluation.

    Used during autonomous research to avoid expensive
    LLM calls for every search candidate.

    The evaluator uses keyword overlap as a lightweight
    first-pass relevance filter.
    """

    text = (
        f"{title} "
        f"{snippet}"
    ).lower()

    gap_words = {
        word.strip(".,:;!?()[]\"'")
        for word in evidence_gap.lower().split()
        if len(
            word.strip(".,:;!?()[]\"'")
        ) >= 4
    }

    matched_words = [
        word
        for word in gap_words
        if word in text
    ]

      # Relevance score
  
    if not gap_words:
        relevance_score = 0.0
    else:
        relevance_score = min(
            len(matched_words) / len(gap_words),
            1.0
        )

    relevance_score = round(
        relevance_score,
        2
    )

      # Source credibility
  
    domain = urlparse(url).netloc.lower()

    academic_domains = (
        ".edu",
        ".ac.",
        "researchgate.net",
        "sciencedirect.com",
        "springer.com",
        "ieee.org",
        "arxiv.org"
    )

    government_domains = (
        ".gov",
        ".gov.in"
    )

    if any(
        domain.endswith(x) or x in domain
        for x in academic_domains
    ):
        credibility = "high"

    elif any(
        x in domain
        for x in government_domains
    ):
        credibility = "high"

    elif domain:
        credibility = "medium"

    else:
        credibility = "low"

      # Deterministic acceptance rule
  
    relevant = (
        relevance_score >= MIN_RELEVANCE_SCORE
    )

    if relevance_score >= HIGH_USEFULNESS_SCORE:
        usefulness = "high"

    elif relevant:
        usefulness = "medium"

    else:
        usefulness = "low"

      # Explain the decision
  
    if relevant:
        reason = (
            f"Matched {len(matched_words)} of "
            f"{len(gap_words)} relevant terms "
            f"from the evidence gap."
        )
    else:
        reason = (
            f"Rejected because only {len(matched_words)} "
            f"of {len(gap_words)} evidence-gap terms matched "
            f"the source. Minimum required score: "
            f"{MIN_RELEVANCE_SCORE:.2f}."
        )

    return {
        "relevant": relevant,
        "relevance_score": relevance_score,
        "credibility": credibility,
        "usefulness": usefulness,
        "reason": reason
    }


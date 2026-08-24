from ddgs import DDGS


def search_web(query: str, max_results: int = 5) -> list[dict]:
    """
    Search the web and return structured research sources.
    """

    results = DDGS().text(
        query,
        region="in-en",
        safesearch="moderate",
        max_results=max_results
    )

    sources = []

    for result in results:
        sources.append({
            "title": result.get("title", ""),
            "url": result.get("href", ""),
            "snippet": result.get("body", "")
        })

    return sources
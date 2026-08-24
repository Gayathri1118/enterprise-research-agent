from sqlalchemy.orm import Session

from ..models import ResearchSource


def store_sources(
    project_id: int,
    sources: list[dict],
    db: Session
) -> list[ResearchSource]:
    """
    Store web search results for a research project.

    Duplicate URLs for the same project are skipped.
    """

    stored_sources = []

    for source in sources:
        url = source.get("url", "").strip()

        if not url:
            continue

        existing_source = db.query(ResearchSource).filter(
            ResearchSource.project_id == project_id,
            ResearchSource.url == url
        ).first()

        if existing_source:
            stored_sources.append(existing_source)
            continue

        research_source = ResearchSource(
            project_id=project_id,
            title=source.get("title", "").strip(),
            url=url,
            snippet=source.get("snippet", "").strip(),
            source_type="web"
        )

        db.add(research_source)
        db.commit()
        db.refresh(research_source)

        stored_sources.append(research_source)

    return stored_sources
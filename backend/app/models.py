from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from datetime import datetime

from .database import Base


class ResearchProject(Base):
    __tablename__ = "research_projects"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    research_question = Column(Text, nullable=False)
    status = Column(String(50), default="created")
    created_at = Column(DateTime, default=datetime.utcnow)


class SubQuestion(Base):
    __tablename__ = "sub_questions"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("research_projects.id"), nullable=False)
    question = Column(Text, nullable=False)
    status = Column(String(50), default="pending")
    created_at = Column(DateTime, default=datetime.utcnow)

class ResearchSource(Base):
    __tablename__ = "research_sources"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(
        Integer,
        ForeignKey("research_projects.id"),
        nullable=False
    )

    title = Column(String(500), nullable=False)
    url = Column(Text, nullable=False)
    snippet = Column(Text)
    content = Column(Text)

    source_type = Column(String(100), default="web")
    created_at = Column(DateTime, default=datetime.utcnow)

class ResearchFinding(Base):
    __tablename__ = "research_findings"

    id = Column(Integer, primary_key=True, index=True)

    project_id = Column(
        Integer,
        ForeignKey("research_projects.id"),
        nullable=False
    )

    source_id = Column(
        Integer,
        ForeignKey("research_sources.id"),
        nullable=False
    )

    claim = Column(Text, nullable=False)
    evidence = Column(Text)
    category = Column(String(100))
    confidence = Column(String(50))

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )
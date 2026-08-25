# Enterprise Research Agent

An evidence-driven AI research agent that autonomously identifies gaps in existing research, searches for additional evidence, evaluates sources, extracts new findings, and re-analyzes the expanded evidence.

## What it does

Traditional research agents often follow: Research question -> Search -> Summarize.

This project goes further:

Research question -> Existing evidence -> Detect evidence gaps -> Generate targeted queries -> Search -> Evaluate sources -> Extract evidence -> Persist findings -> Re-analyze -> Repeat.

## Key Features

- Evidence-driven research
- Automatic evidence-gap detection
- Targeted follow-up query generation
- Autonomous web research
- Deterministic source relevance evaluation
- Web source extraction
- Structured finding extraction using a local LLM
- Multi-source agreement detection
- Contradiction detection
- Evidence validation
- Persistent research state
- Duplicate source and finding protection
- Bounded multi-round autonomous research

## Architecture

`	ext
Research Question
       |
       v
Existing Findings
       |
       v
Evidence Analyzer
       |
       v
Evidence Gaps
       |
       v
Gap Query Planner
       |
       v
Web Search
       |
       v
Source Evaluator
       |
       v
Accepted Sources
       |
       v
Source Storage
       |
       v
Source Extraction
       |
       v
Finding Extraction
       |
       v
Persistent Database
       |
       v
Re-analyze Evidence
       |
       v
Next Research Round
`

## Autonomous Research Loop

1. Load existing findings
2. Analyze evidence
3. Identify evidence gaps
4. Generate targeted queries
5. Search the web
6. Evaluate candidate sources
7. Store accepted sources
8. Extract source content
9. Extract structured findings
10. Persist new findings
11. Re-analyze the expanded evidence
12. Repeat until the stopping condition is reached

The system can stop when no sufficiently relevant evidence is found.

## Evidence Validation

The LLM proposes relationships between findings, but Python validates them.

For example:

`	ext
LLM proposes: Finding 1 + Finding 36 = agreement

Python checks:
- Do both findings exist?
- Do they come from different sources?

Accept / Reject
`

This prevents unsupported LLM-generated finding IDs and single-source claims from being treated as multi-source agreements.

## Example

Research question:

How is AI transforming retail operations?

The agent can identify evidence gaps, generate targeted searches, evaluate candidate sources, and either add useful evidence or stop when sufficiently relevant evidence cannot be found.

Example:

`	ext
38 findings
    |
    v
Evidence gap
    |
    v
Targeted queries
    |
    v
Useful source
    |
    v
New findings
    |
    v
Re-analysis
`

If no sufficiently relevant source is found, the agent keeps the evidence gap instead of forcing unsupported evidence into the research.

## Technology Stack

- Python
- FastAPI
- SQLAlchemy
- SQLite
- Ollama
- Mistral local LLM
- Requests
- BeautifulSoup
- Web search

## Running Locally

### Install dependencies

`powershell
pip install -r requirements.txt
`

### Start Ollama

Make sure Ollama is running and the configured model is available:

mistral:latest

### Start FastAPI

`powershell
uvicorn app.main:app --reload
`

Open Swagger:

http://127.0.0.1:8000/docs

## Autonomous Research API

`	ext
POST /research/{project_id}/autonomous-research
`

Example:

`	ext
POST /research/4/autonomous-research
`

The endpoint returns the research question, findings analyzed, research rounds, evidence gaps, generated queries, candidate sources, accepted sources, new findings, and final evidence analysis.

## Testing

`powershell
python test_evidence_analyzer.py
python test_source_evaluator.py
python test_autonomous_research.py
python -m compileall app
`

## Design Principles

### LLMs propose, deterministic code validates

The LLM handles reasoning and candidate analysis. Python enforces structural rules around its output.

### Evidence over confidence

The system prefers explicit supporting evidence over unsupported summaries.

### Autonomous does not mean uncontrolled

The research loop is bounded by maximum research rounds, follow-up queries, search results, and local LLM processing limits.

### Graceful stopping

When useful evidence cannot be found, the agent stops rather than forcing an answer.

## Current Status

The core autonomous research backend is implemented and tested.

- Research ingestion: Complete
- Source extraction: Complete
- Finding extraction: Complete
- Evidence analysis: Complete
- Evidence-gap detection: Complete
- Targeted query generation: Complete
- Source evaluation: Complete
- Autonomous follow-up research: Complete
- Persistent findings: Complete
- Multi-round research: Complete
- Agreement validation: Complete
- Duplicate protection: Complete
- FastAPI autonomous endpoint: Complete

## Future Improvements

- Stronger semantic source evaluation
- Research-scope drift detection
- Source credibility ranking
- Citation-aware final reports
- Research progress visualization
- Human approval checkpoints
- Evaluation benchmarks
- Parallel source processing
- Evidence-backed final report generation

## Core Idea

The goal is not simply to make an AI search the web.

The goal is to make an AI system that can recognize: I do not have enough evidence to answer this properly.

It can then autonomously identify the missing evidence and search specifically for it.

That evidence-driven feedback loop is the core of the Enterprise Research Agent.

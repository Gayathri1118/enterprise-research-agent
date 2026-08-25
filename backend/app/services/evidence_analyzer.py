import json

from .llm_service import generate_text


def _parse_json_response(response: str) -> dict:
    """
    Parse an LLM JSON response.

    Handles:
    - normal JSON
    - JSON surrounded by extra text
    """

    try:
        data = json.loads(response)

        if not isinstance(data, dict):
            raise ValueError(
                "Evidence analysis must be a JSON object"
            )

        return data

    except json.JSONDecodeError:
        pass

    # Try extracting the JSON object from surrounding text.
    start = response.find("{")
    end = response.rfind("}")

    if start == -1 or end == -1 or end <= start:
        raise ValueError(
            f"LLM returned invalid evidence analysis: {response}"
        )

    json_text = response[start:end + 1]

    try:
        data = json.loads(json_text)

    except json.JSONDecodeError as error:
        raise ValueError(
            f"LLM returned malformed evidence analysis: {response}"
        ) from error

    if not isinstance(data, dict):
        raise ValueError(
            "Evidence analysis must be a JSON object"
        )

    return data


def _build_finding_source_map(
    findings: list[dict]
) -> dict:
    """
    Build a mapping:

        finding_id -> source_id
    """

    finding_source_map = {}

    for finding in findings:

        finding_id = finding.get("id")
        source_id = finding.get("source_id")

        if finding_id is not None:
            finding_source_map[finding_id] = source_id

    return finding_source_map


def _clean_finding_ids(
    finding_ids,
    finding_source_map: dict
) -> list:
    """
    Keep only valid finding IDs supplied in the original findings.

    Duplicate IDs are removed while preserving order.
    """

    if not isinstance(finding_ids, list):
        return []

    cleaned_ids = []

    for finding_id in finding_ids:

        if finding_id not in finding_source_map:
            continue

        if finding_id in cleaned_ids:
            continue

        cleaned_ids.append(finding_id)

    return cleaned_ids


def _validate_agreements(
    agreements: list,
    findings: list[dict]
) -> list:
    """
    Deterministically validate LLM-generated agreements.

    An agreement is valid only when:
    1. It contains at least two finding IDs.
    2. Those findings exist in the supplied findings.
    3. The findings come from at least two different sources.
    """

    finding_source_map = _build_finding_source_map(
        findings
    )

    validated_agreements = []

    for agreement in agreements:

        if not isinstance(agreement, dict):
            continue

        finding_ids = _clean_finding_ids(
            agreement.get("finding_ids", []),
            finding_source_map
        )

        # Agreement requires at least two findings.
        if len(finding_ids) < 2:
            continue

        source_ids = {
            finding_source_map[finding_id]
            for finding_id in finding_ids
            if finding_source_map[finding_id] is not None
        }

        # Agreement requires at least two independent sources.
        if len(source_ids) < 2:
            continue

        validated_agreement = dict(agreement)
        validated_agreement["finding_ids"] = finding_ids

        validated_agreements.append(
            validated_agreement
        )

    return validated_agreements


def _validate_contradictions(
    contradictions: list,
    findings: list[dict]
) -> list:
    """
    Validate contradiction finding references.

    Contradictions must:
    - reference existing findings
    - contain at least two findings
    - involve at least two different sources
    """

    finding_source_map = _build_finding_source_map(
        findings
    )

    validated_contradictions = []

    for contradiction in contradictions:

        if not isinstance(contradiction, dict):
            continue

        finding_ids = _clean_finding_ids(
            contradiction.get("finding_ids", []),
            finding_source_map
        )

        if len(finding_ids) < 2:
            continue

        source_ids = {
            finding_source_map[finding_id]
            for finding_id in finding_ids
            if finding_source_map[finding_id] is not None
        }

        if len(source_ids) < 2:
            continue

        validated_contradiction = dict(
            contradiction
        )

        validated_contradiction[
            "finding_ids"
        ] = finding_ids

        validated_contradictions.append(
            validated_contradiction
        )

    return validated_contradictions


def _validate_major_themes(
    major_themes: list,
    findings: list[dict]
) -> list:
    """
    Validate major-theme finding references.

    A theme may contain findings from one or more sources,
    but every referenced finding must actually exist.
    """

    finding_source_map = _build_finding_source_map(
        findings
    )

    validated_themes = []

    for theme in major_themes:

        if not isinstance(theme, dict):
            continue

        finding_ids = _clean_finding_ids(
            theme.get("finding_ids", []),
            finding_source_map
        )

        # A theme without valid evidence is not useful.
        if not finding_ids:
            continue

        validated_theme = dict(theme)
        validated_theme["finding_ids"] = finding_ids

        validated_themes.append(
            validated_theme
        )

    return validated_themes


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
        raise ValueError(
            "No findings supplied for evidence analysis"
        )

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

Return ONLY valid JSON.

Required structure:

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

STRICT JSON RULES:

- Every object property MUST have a comma before the next property.
- Every string MUST use double quotes.
- Do not omit commas.
- Do not use trailing commas.
- Return JSON that Python json.loads() can parse directly.
- Do not include markdown.
- Do not include explanations outside the JSON.

ANALYSIS RULES:

- Only use information present in the supplied findings.
- Do not invent facts.
- Do not invent finding IDs.
- finding_ids must refer to IDs present in the supplied findings.
- An agreement requires findings from at least TWO different source_ids.
- Never classify a single finding as an agreement.
- A contradiction requires at least TWO findings from at least TWO different sources.
- Major themes may contain one or more findings, but every finding ID must exist.
- Do not call differently worded claims contradictory unless they actually conflict.
- If there are no genuine contradictions, return [].
- Evidence gaps should describe missing or weak evidence.
- Keep summaries concise.
"""

    response = generate_text(prompt)

    try:
        data = _parse_json_response(response)

    except ValueError:

        repair_prompt = f"""
The following response was intended to be JSON but is invalid:

{response}

Repair the JSON syntax.

IMPORTANT:

- Preserve the exact meaning.
- Do not add facts.
- Do not remove findings.
- Do not change finding IDs.
- Every object property must be separated by commas.
- Every string must use double quotes.
- Return ONLY valid JSON.
"""

        repaired_response = generate_text(
            repair_prompt
        )

        try:
            data = _parse_json_response(
                repaired_response
            )

        except ValueError as error:
            raise ValueError(
                "LLM returned invalid evidence analysis "
                "even after JSON repair attempt:\n"
                f"{repaired_response}"
            ) from error

    agreements = (
        data.get("agreements", [])
        if isinstance(
            data.get("agreements", []),
            list
        )
        else []
    )

    contradictions = (
        data.get("contradictions", [])
        if isinstance(
            data.get("contradictions", []),
            list
        )
        else []
    )

    evidence_gaps = (
        data.get("evidence_gaps", [])
        if isinstance(
            data.get("evidence_gaps", []),
            list
        )
        else []
    )

    major_themes = (
        data.get("major_themes", [])
        if isinstance(
            data.get("major_themes", []),
            list
        )
        else []
    )

     
    # Deterministic validation
 

    agreements = _validate_agreements(
        agreements=agreements,
        findings=findings
    )

    contradictions = _validate_contradictions(
        contradictions=contradictions,
        findings=findings
    )

    major_themes = _validate_major_themes(
        major_themes=major_themes,
        findings=findings
    )

    return {
        "agreements": agreements,
        "contradictions": contradictions,
        "evidence_gaps": evidence_gaps,
        "major_themes": major_themes
    }

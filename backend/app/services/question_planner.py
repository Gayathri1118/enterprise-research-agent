import json

from .llm_service import generate_text


def generate_questions(research_question: str) -> list[str]:
    prompt = f"""
You are an enterprise research planning agent.

Given the following research question:

"{research_question}"

Generate exactly 5 focused research questions that should be investigated
to answer the main research question.

The questions should cover different dimensions such as:
- technology or methods
- business impact
- benefits
- risks or challenges
- future trends or implications

Return ONLY valid JSON in exactly this format:

{{
    "questions": [
        "Question 1",
        "Question 2",
        "Question 3",
        "Question 4",
        "Question 5"
    ]
}}

Do not include markdown.
Do not include explanations.
Do not include any text outside the JSON.
"""

    response = generate_text(prompt)

    try:
        data = json.loads(response)

        questions = data.get("questions", [])

        if not isinstance(questions, list):
            raise ValueError("Questions must be a list")

        return [
            question.strip()
            for question in questions
            if isinstance(question, str) and question.strip()
        ]

    except (json.JSONDecodeError, ValueError):
        raise ValueError(
            f"LLM returned an invalid question format: {response}"
        )
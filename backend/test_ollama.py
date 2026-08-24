from app.services.llm_service import generate_text


prompt = """
Give me exactly three research questions about how artificial intelligence
is transforming retail operations.

Return only the three questions as a numbered list.
"""

result = generate_text(prompt)

print(result)
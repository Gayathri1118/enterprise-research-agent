from app.services.finding_extractor import extract_findings


research_question = "How is AI transforming retail operations?"

source_title = "AI in Retail | IBM"

source_content = """
Artificial intelligence in retail encompasses the use of AI technologies
to enhance customer experience, business operations and decision-making.
AI-driven systems analyze data, automate processes and enable more
personalized and efficient experiences for customers and retailers.

AI-powered retail technologies are applied across online and physical
stores, impacting product recommendations, pricing, inventory management
and customer service.
"""


findings = extract_findings(
    research_question,
    source_title,
    source_content
)

print("\nExtracted Findings:\n")

for index, finding in enumerate(findings, start=1):
    print(f"\n--- Finding {index} ---")
    print("Claim:", finding["claim"])
    print("Evidence:", finding["evidence"])
    print("Category:", finding["category"])
    print("Confidence:", finding["confidence"])
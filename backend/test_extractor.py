from app.services.source_extractor import extract_source_content


url = "https://www.ibm.com/think/topics/ai-in-retail"

content = extract_source_content(url)

print("Content length:", len(content))
print("\nFirst 2000 characters:\n")
print(content[:2000])
from app.services.source_search import search_web


query = "How is AI transforming retail operations?"

results = search_web(query, max_results=5)

for index, result in enumerate(results, start=1):
    print(f"\n--- Result {index} ---")
    print("Title:", result["title"])
    print("URL:", result["url"])
    print("Snippet:", result["snippet"])
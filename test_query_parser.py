from query_parser import parse_filters
import vertexai

PROJECT_ID = "alloydbtest-374215"
REGION = "us-central1"
vertexai.init(project=PROJECT_ID, location=REGION)

queries = [
    "Calvin Klein dresses",
    "shoes under $50",
    "nike running shoes over $100",
    "red dress" 
]

print("Testing Query Parser with Gemini...")
for q in queries:
    print(f"\nQuery: {q}")
    filters = parse_filters(q)
    print(f"Filters: {filters}")
    
    if "Calvin Klein" in q and filters.get("brand") == "Calvin Klein":
        print("SUCCESS: Brand extracted.")
    elif "under $50" in q and filters.get("max_price") == 50.0:
        print("SUCCESS: Price extracted.")

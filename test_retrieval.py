
from app.rag.engine import retrieve_chunks

question = "What are the objectives of the proposed system?"

results = retrieve_chunks(question)

print("\n--- RETRIEVED RESULTS ---")

for i, result in enumerate(results, start=1):
    print(f"\n--- RESULT {i} ---")
    print("Page:", result["page"])
    print("Distance:", round(result["distance"], 4))
    print("Content:")
    print(result["text"])

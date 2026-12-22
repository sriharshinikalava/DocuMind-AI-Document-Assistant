
from app.rag.engine import collection, tokenize_text
from app.rag.embeddings import generate_embeddings
from rank_bm25 import BM25Okapi

data = collection.get(include=["documents", "metadatas"])

docs = data["documents"]
metas = data["metadatas"]
ids = data["ids"]

target_index = next(
    (
        i for i, (doc, meta) in enumerate(zip(docs, metas))
        if int(meta["page"]) == 14
        and "Predict energy consumption" in doc
    ),
    None
)

if target_index is None:
    print("TARGET CHUNK NOT FOUND")
    raise SystemExit

target_id = ids[target_index]
target_doc = docs[target_index]

print("TARGET FOUND")
print("Page:", metas[target_index]["page"])
print("Chunk ID:", target_id)
print("Text:", target_doc[:200])

tokenized_docs = [tokenize_text(doc) for doc in docs]
bm25 = BM25Okapi(tokenized_docs)

questions = [
    "What are the objectives of the proposed system?",
    "Predict energy consumption of electric city buses accurately using ML"
]

for question in questions:
    print("\n" + "=" * 60)
    print("QUESTION:", question)

    query_embedding = generate_embeddings([question])

    results = collection.query(
        query_embeddings=query_embedding,
        n_results=collection.count()
    )

    semantic_ids = results["ids"][0]
    semantic_distances = results["distances"][0]

    semantic_rank = semantic_ids.index(target_id) + 1
    semantic_distance = semantic_distances[semantic_rank - 1]

    scores = bm25.get_scores(tokenize_text(question))
    ranked_indices = sorted(
        [i for i, score in enumerate(scores) if score > 0],
        key=lambda i: scores[i],
        reverse=True
    )

    bm25_rank = (
        ranked_indices.index(target_index) + 1
        if target_index in ranked_indices else "NOT FOUND"
    )

    print("Semantic Rank:", semantic_rank)
    print("Semantic Distance:", round(semantic_distance, 4))
    print("BM25 Rank:", bm25_rank)
    print("BM25 Score:", round(float(scores[target_index]), 4))

    print("\nTop 5 Semantic Results:")
    for i in range(5):
        idx = ids.index(semantic_ids[i])
        print(
            f"Rank {i+1} | Page {metas[idx]['page']} | "
            f"Distance {semantic_distances[i]:.4f}"
        )

    print("\nTop 5 BM25 Results:")
    for rank, idx in enumerate(ranked_indices[:5], 1):
        print(
            f"Rank {rank} | Page {metas[idx]['page']} | "
            f"Score {scores[idx]:.4f}"
        )

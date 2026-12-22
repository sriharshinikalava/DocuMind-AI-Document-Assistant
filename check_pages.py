
'''from app.services.document_service import extract_text_from_pdf
from app.rag.chunking import create_chunks
from pathlib import Path

folder = Path("data/uploads")
pdf_file = max(folder.glob("*.pdf"), key=lambda x: x.stat().st_mtime)

pages = extract_text_from_pdf(str(pdf_file))

for page in pages:
    if page["page"] == 14:
        chunks = create_chunks(page["text"])

        for i, chunk in enumerate(chunks, start=1):
            print(f"\n--- CHUNK {i} ---")
            print(chunk)

-------------------------------------------

from app.rag.engine import collection

results = collection.get(
    include=["documents", "metadatas"]
)

for doc, metadata in zip(
    results["documents"],
    results["metadatas"]
):
    if "Predict energy consumption" in doc:
        print("OBJECTIVES CHUNK FOUND!")
        print("\nDocument:")
        print(doc)
        print("\nMetadata:")
        print(metadata)

-------------------------------------------

from app.rag.engine import retrieve_chunks

question = "What are the objectives of the proposed system?"

results = retrieve_chunks(question)

for i, item in enumerate(results, start=1):
    print(f"\n--- RESULT {i} ---")
    print("Filename:", item["filename"])
    print("Page:", item["page"])
    print("Distance:", item["distance"])
    print("Text:", item["text"])

------------------------------------------


from app.rag.engine import collection, generate_embeddings

question = "What are the objectives of the proposed system?"

query_vector = generate_embeddings([question])

results = collection.query(
    query_embeddings=query_vector,
    n_results=collection.count(),
    include=["documents", "metadatas", "distances"]
)

for doc, meta, distance in zip(
    results["documents"][0],
    results["metadatas"][0],
    results["distances"][0]
):
    if "Predict energy consumption" in doc:
        print("OBJECTIVES CHUNK DISTANCE:", distance)
        print("PAGE:", meta["page"])
        print("TEXT:", doc)

------------------------------------------

from app.rag.engine import collection, generate_embeddings

questions = [
    "What are the objectives of the proposed system?",
    "Predict energy consumption of electric city buses accurately using ML",
    "List the five objectives mentioned under Objectives section",
    "What are the goals of this electric bus energy prediction project?"
]

results = collection.get(
    include=["documents", "metadatas"]
)

objective_doc = None

for doc, metadata in zip(results["documents"], results["metadatas"]):
    if "Predict energy consumption" in doc:
        objective_doc = doc
        break

if objective_doc:
    objective_vector = generate_embeddings([objective_doc])[0]

    for question in questions:
        question_vector = generate_embeddings([question])[0]

        import numpy as np

        distance = 1 - np.dot(
            objective_vector, question_vector
        )

        print(f"\nQuestion: {question}")
        print(f"Distance: {distance:.4f}")

--------------------------------------

from app.rag.engine import retrieve_chunks

question = "What are the objectives of the proposed system?"

results = retrieve_chunks(question)

for i, item in enumerate(results, start=1):
    print(f"\n--- RESULT {i} ---")
    print("Filename:", item["filename"])
    print("Page:", item["page"])
    print("Distance:", item["distance"])
    print("Semantic Match:", item["semantic_match"])
    print("Keyword Score:", item["keyword_score"])
    print("Text:", item["text"])
'''


from app.rag.engine import collection, generate_embeddings
import numpy as np

results = collection.get(
    include=["documents", "metadatas"]
)

for doc, meta in zip(results["documents"], results["metadatas"]):
    if "Predict energy consumption" in doc:
        print("OBJECTIVES CHUNK FOUND")
        print("Page:", meta["page"])
        print("\nObjective text:\n", doc)

        questions = [
            "Predict energy consumption of electric city buses accurately using ML",
            "What are the goals of this electric bus energy prediction project?",
            "What are the objectives of the proposed system?"
        ]

        doc_vector = generate_embeddings([doc])[0]

        for question in questions:
            question_vector = generate_embeddings([question])[0]

            distance = 1 - np.dot(doc_vector, question_vector)

            print("\nQuestion:", question)
            print("Distance:", round(float(distance), 4))

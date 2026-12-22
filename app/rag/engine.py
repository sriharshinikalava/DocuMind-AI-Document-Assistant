
import uuid
import requests
import chromadb
import re

from rank_bm25 import BM25Okapi
from sentence_transformers import CrossEncoder

from app.config import (
    CHROMA_DIR,
    GROQ_API_KEY,
    GROQ_MODEL,
    TOP_K
)

from app.rag.embeddings import generate_embeddings


# ==========================================
# 1. CHROMADB INITIALIZATION
# ==========================================

client = chromadb.PersistentClient(
    path=str(CHROMA_DIR)
)

collection = client.get_or_create_collection(
    name="documents",
    metadata={"hnsw:space": "cosine"}
)


def reset_collection():
    """Delete old document collection and create a fresh one."""
    global collection

    client.delete_collection(name="documents")

    collection = client.create_collection(
        name="documents",
        metadata={"hnsw:space": "cosine"}
    )


# ==========================================
# 2. TEXT TOKENIZATION
# ==========================================

def tokenize_text(text: str):
    """Convert text into lowercase tokens."""
    return re.findall(r"\b\w+\b", text.lower())


# ==========================================
# 3. QUERY EXPANSION
# ==========================================

def expand_query(question: str):
    """Generate alternative queries using Groq."""

    if not GROQ_API_KEY:
        print("Groq API key missing. Using original query.")
        return [question]

    prompt = f"""
You are a query expansion assistant for a general-purpose
AI document retrieval system.

Generate 3 alternative search queries.

Rules:
1. Preserve the original meaning.
2. Use different natural-language phrasings.
3. Include useful synonyms.
4. Do not assume a specific domain.
5. Do not invent facts.
6. Return only 3 queries, one per line.

Original question:
{question}
"""

    try:
        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": GROQ_MODEL,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0.2
            },
            timeout=30
        )

        response.raise_for_status()

        content = response.json()["choices"][0]["message"]["content"]

        queries = [question]

        for line in content.splitlines():
            query = re.sub(
                r"^\s*(?:[-*]|\d+[.)])\s*",
                "",
                line
            ).strip()

            if query and query.lower() not in {
                q.lower() for q in queries
            }:
                queries.append(query)

        return queries[:4]

    except Exception as e:
        print("Query expansion error:", e)
        return [question]


# ==========================================
# 4. ADD DOCUMENT CHUNKS
# ==========================================

def add_chunks(chunks, filename, pages):
    """Store document chunks and their embeddings."""

    if not chunks:
        raise ValueError("No text chunks available to store.")

    if len(chunks) != len(pages):
        raise ValueError("Chunks and page numbers count must match.")

    embeddings = generate_embeddings(chunks)

    ids = [str(uuid.uuid4()) for _ in chunks]

    metadatas = [
        {
            "filename": filename,
            "page": pages[i]
        }
        for i in range(len(chunks))
    ]

    collection.add(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas
    )

    return len(chunks)


# ==========================================
# 5. CROSS-ENCODER RERANKER
# ==========================================

RERANKER_MODEL_NAME = "cross-encoder/ms-marco-MiniLM-L-6-v2"

_reranker = None


def get_reranker():
    """Load CrossEncoder model only once."""

    global _reranker

    if _reranker is None:

        print("\nLoading CrossEncoder model...")

        _reranker = CrossEncoder(
            RERANKER_MODEL_NAME,
            max_length=512
        )

        print("CrossEncoder model loaded successfully.")

    return _reranker


def rerank_chunks(question, candidates):
    """
    Re-rank retrieved chunks using question-document relevance.

    CrossEncoder evaluates each question and document pair.
    """

    if not candidates:
        return []

    model = get_reranker()

    pairs = [
        [question, item["text"]]
        for item in candidates
    ]

    scores = model.predict(
        pairs,
        batch_size=16,
        show_progress_bar=False
    )

    for item, score in zip(candidates, scores):

        item["rerank_score"] = float(score)

    reranked_results = sorted(
        candidates,
        key=lambda item: item["rerank_score"],
        reverse=True
    )

    return reranked_results


# ==========================================
# 6. HYBRID RETRIEVAL + RRF
# ==========================================

def retrieve_chunks(question: str):
    """
    Retrieve relevant chunks using:
    1. Semantic Search
    2. BM25 Keyword Search
    3. Reciprocal Rank Fusion
    4. CrossEncoder Re-ranking
    """

    total_documents = collection.count()

    if total_documents == 0:
        return []

    print("\nOriginal Query:", question)

    # --------------------------------------
    # STEP 1: Fetch all documents
    # --------------------------------------

    all_data = collection.get(
        include=["documents", "metadatas"]
    )

    all_documents = all_data["documents"]
    all_metadata = all_data["metadatas"]

    # --------------------------------------
    # STEP 2: Candidate limit
    # --------------------------------------

    candidate_limit = min(
        total_documents,
        max(20, TOP_K * 5)
    )

    print("Total documents:", total_documents)
    print("Candidate limit:", candidate_limit)

    # --------------------------------------
    # STEP 3: BM25 initialization
    # --------------------------------------

    tokenized_documents = [
        tokenize_text(doc)
        for doc in all_documents
    ]

    bm25 = BM25Okapi(tokenized_documents)

    tokenized_query = tokenize_text(question)

    keyword_scores = bm25.get_scores(tokenized_query)

    # Consider only positive BM25 matches
    positive_indices = [
        i for i, score in enumerate(keyword_scores)
        if score > 0
    ]

    keyword_indices = sorted(
        positive_indices,
        key=lambda i: keyword_scores[i],
        reverse=True
    )

    keyword_indices = keyword_indices[:candidate_limit]

    # --------------------------------------
    # STEP 4: Semantic Search
    # --------------------------------------

    query_vector = generate_embeddings([question])

    semantic_results = collection.query(
        query_embeddings=query_vector,
        n_results=candidate_limit
    )

    semantic_documents = semantic_results["documents"][0]
    semantic_metadata = semantic_results["metadatas"][0]
    semantic_distances = semantic_results["distances"][0]

    # --------------------------------------
    # STEP 5: Initialize RRF
    # --------------------------------------

    RRF_K = 60

    SEMANTIC_WEIGHT = 1.0
    KEYWORD_WEIGHT = 1.5

    rrf_scores = {}
    result_details = {}

    # --------------------------------------
    # STEP 6: Semantic RRF scoring
    # --------------------------------------

    for rank, (doc, meta, distance) in enumerate(
        zip(
            semantic_documents,
            semantic_metadata,
            semantic_distances
        ),
        start=1
    ):

        key = (
            meta["filename"],
            meta["page"],
            doc
        )

        score = SEMANTIC_WEIGHT / (RRF_K + rank)

        rrf_scores[key] = (
            rrf_scores.get(key, 0.0) + score
        )

        if key not in result_details:

            result_details[key] = {
                "text": doc,
                "filename": meta["filename"],
                "page": meta["page"],
                "distance": distance,
                "semantic_match": True,
                "keyword_score": 0.0,
                "semantic_rank": rank,
                "keyword_rank": None
            }

        else:

            result_details[key]["distance"] = min(
                result_details[key]["distance"],
                distance
            )

            result_details[key]["semantic_rank"] = min(
                result_details[key]["semantic_rank"],
                rank
            )

            result_details[key]["semantic_match"] = True

    # --------------------------------------
    # STEP 7: BM25 RRF scoring
    # --------------------------------------

    for rank, index in enumerate(
        keyword_indices,
        start=1
    ):

        doc = all_documents[index]
        meta = all_metadata[index]

        key = (
            meta["filename"],
            meta["page"],
            doc
        )

        score = KEYWORD_WEIGHT / (RRF_K + rank)

        rrf_scores[key] = (
            rrf_scores.get(key, 0.0) + score
        )

        if key not in result_details:

            result_details[key] = {
                "text": doc,
                "filename": meta["filename"],
                "page": meta["page"],
                "distance": None,
                "semantic_match": False,
                "keyword_score": float(keyword_scores[index]),
                "semantic_rank": None,
                "keyword_rank": rank
            }

        else:

            result_details[key]["keyword_rank"] = rank

            result_details[key]["keyword_score"] = max(
                result_details[key]["keyword_score"],
                float(keyword_scores[index])
            )

    # --------------------------------------
    # STEP 8: Initial RRF ranking
    # --------------------------------------

    ranked_results = sorted(
        result_details.values(),
        key=lambda item: rrf_scores[
            (
                item["filename"],
                item["page"],
                item["text"]
            )
        ],
        reverse=True
    )

    # Attach RRF scores
    for item in ranked_results:

        key = (
            item["filename"],
            item["page"],
            item["text"]
        )

        item["rrf_score"] = rrf_scores[key]

    print("\nSemantic candidates:", len(semantic_documents))
    print("BM25 candidates:", len(keyword_indices))
    print("Unique candidates:", len(ranked_results))

    print("\nTop RRF Candidates:")

    for rank, item in enumerate(
        ranked_results[:10],
        start=1
    ):

        print(
            f"Rank {rank} | "
            f"Page {item['page']} | "
            f"RRF: {item['rrf_score']:.5f} | "
            f"Semantic: {item['semantic_rank']} | "
            f"BM25: {item['keyword_rank']}"
        )

    # --------------------------------------
    # STEP 9: CrossEncoder Re-ranking
    # --------------------------------------

    print("\nApplying CrossEncoder Re-ranking...")

    reranked_results = rerank_chunks(
        question,
        ranked_results
    )

    # --------------------------------------
    # STEP 10: Final Results
    # --------------------------------------

    print("\nFinal Re-ranked Results:")

    for rank, item in enumerate(
        reranked_results[:TOP_K],
        start=1
    ):

        print(
            f"Rank {rank} | "
            f"Page {item['page']} | "
            f"RRF: {item['rrf_score']:.5f} | "
            f"Relevance: {item['rerank_score']:.5f}"
        )

    return reranked_results[:TOP_K]


# ==========================================
# 7. ANSWER GENERATION
# ==========================================


def generate_answer(question, sources):
    """Generate a grounded answer using retrieved context."""

    # Check whether relevant sources are available
    if not sources:
        return (
            "The uploaded document does not contain relevant "
            "information to answer this question."
        )

    # Prepare context from retrieved document chunks
    context = "\n\n".join(
        [
            f"Source: {s['filename']}, Page: {s['page']}\n{s['text']}"
            for s in sources
        ]
    )

    # If Groq API key is not configured, return retrieved passages
    if not GROQ_API_KEY:
        return (
            "No Groq API key configured. Here are the relevant "
            "passages retrieved from your documents:\n\n" + context
        )

    # Prepare the prompt
    prompt = f"""
You are an AI document assistant.

Answer the question using ONLY the provided context.

If the answer is not available in the context,
say that the uploaded document does not contain the answer.

Do not invent facts.

Context:
{context}

Question:
{question}
"""

    # Send request to Groq API
    response = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "model": GROQ_MODEL,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.2
        },
        timeout=60
    )

    print("Groq Status:", response.status_code)

    response.raise_for_status()

    return response.json()["choices"][0]["message"]["content"]


# ==========================================
# 8. COMPLETE RAG PIPELINE
# ==========================================

def ask_question(question: str):
    """Complete RAG pipeline."""

    if collection.count() == 0:
        raise ValueError("Please upload a document first.")

    sources = retrieve_chunks(question)

    answer = generate_answer(
        question,
        sources
    )

    return {
        "answer": answer,
        "sources": sources
    }

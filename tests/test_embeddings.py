
from app.rag.embeddings import generate_embeddings


def test_generate_embeddings():

    texts = [
        "I love Python",
        "Python is a programming language"
    ]

    result = generate_embeddings(texts)

    assert len(result) == 2
    assert len(result[0]) == 384
    assert len(result[1]) == 384

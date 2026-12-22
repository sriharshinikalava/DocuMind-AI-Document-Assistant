
from sentence_transformers import SentenceTransformer
from app.config import EMBEDDING_MODEL

# Load the model once and reuse it
model = SentenceTransformer(EMBEDDING_MODEL)


def generate_embeddings(texts: list[str]):
    """
    Convert text into numerical vectors.
    """

    vectors = model.encode(
        texts,
        normalize_embeddings=True
    )

    return vectors.tolist()

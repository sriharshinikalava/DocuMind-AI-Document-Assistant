
import re


def create_chunks(
    text: str,
    chunk_size: int = 800,
    overlap: int = 150
):
    """
    Split document text into overlapping,
    sentence-aware chunks.
    """

    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size")

    if not text or not text.strip():
        return []

    # Split text into sentences
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())

    chunks = []
    current_chunk = ""

    for sentence in sentences:

        sentence = sentence.strip()

        if not sentence:
            continue

        # Handle sentences longer than chunk_size
        if len(sentence) > chunk_size:

            if current_chunk:
                chunks.append(current_chunk.strip())
                current_chunk = ""

            start = 0

            while start < len(sentence):
                end = start + chunk_size
                part = sentence[start:end].strip()

                if part:
                    chunks.append(part)

                start += chunk_size - overlap

            continue

        # Add sentence to current chunk
        if len(current_chunk) + len(sentence) + 1 <= chunk_size:

            current_chunk += " " + sentence if current_chunk else sentence

        else:

            if current_chunk:
                chunks.append(current_chunk.strip())

            # Preserve overlap from previous chunk
            words = current_chunk.split()
            overlap_text = ""

            for word in reversed(words):
                candidate = (word + " " + overlap_text).strip()

                if len(candidate) > overlap:
                    break

                overlap_text = candidate

            current_chunk = (
                overlap_text + " " + sentence
                if overlap_text
                else sentence
            )

    if current_chunk.strip():
        chunks.append(current_chunk.strip())

    return chunks

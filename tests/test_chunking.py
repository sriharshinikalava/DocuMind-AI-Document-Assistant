
import pytest

from app.rag.chunking import create_chunks


def test_empty_text():
    assert create_chunks("") == []


def test_short_text():
    text = "Python is a programming language."

    result = create_chunks(text, 100, 20)

    assert len(result) == 1
    assert result[0] == text


def test_chunk_overlap():
    text = "A" * 1000

    result = create_chunks(text, 200, 50)

    assert len(result) > 1

    # The end of the first chunk overlaps
    # with the beginning of the second chunk.
    assert result[0][-50:] == result[1][:50]


def test_invalid_chunk_size():
    with pytest.raises(ValueError):
        create_chunks("Hello", 0, 0)


def test_invalid_overlap():
    with pytest.raises(ValueError):
        create_chunks("Hello", 100, 100)

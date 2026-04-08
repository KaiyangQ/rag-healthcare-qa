from app.ingestion.chunker import Chunker


def test_chunker_splits_text():
    chunker = Chunker(chunk_size=100, chunk_overlap=20)
    text = "This is a long text about Parkinson's Disease. " * 20
    chunks = chunker.split(text, metadata={"pmid": "12345", "title": "Test"})

    assert len(chunks) > 1
    for chunk in chunks:
        assert "text" in chunk
        assert chunk["metadata"]["pmid"] == "12345"
        assert len(chunk["text"]) <= 120  # chunk_size + some tolerance


def test_chunker_preserves_metadata():
    chunker = Chunker()
    chunks = chunker.split("Short text.", metadata={"source": "test"})

    assert len(chunks) == 1
    assert chunks[0]["metadata"]["source"] == "test"


def test_chunker_handles_empty_text():
    chunker = Chunker()
    chunks = chunker.split("", metadata={})
    assert chunks == [] or all(c["text"].strip() == "" for c in chunks)

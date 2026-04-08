from typing import Optional

from langchain_text_splitters import RecursiveCharacterTextSplitter


class Chunker:
    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 100):
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""],
        )

    def split(self, text: str, metadata: Optional[dict] = None) -> list[dict]:
        """Split text into chunks with metadata."""
        chunks = self.splitter.split_text(text)
        return [
            {"text": chunk, "metadata": metadata or {}}
            for chunk in chunks
        ]

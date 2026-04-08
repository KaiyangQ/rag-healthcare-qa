import fitz  # PyMuPDF


class PDFParser:
    def extract_text(self, pdf_path: str) -> str:
        """Extract text content from a PDF file."""
        doc = fitz.open(pdf_path)
        text_parts = []
        for page in doc:
            text_parts.append(page.get_text())
        doc.close()
        return "\n".join(text_parts)

    def extract_pages(self, pdf_path: str) -> list[dict]:
        """Extract text per page with metadata."""
        doc = fitz.open(pdf_path)
        pages = []
        for i, page in enumerate(doc):
            pages.append({"page_number": i + 1, "text": page.get_text()})
        doc.close()
        return pages

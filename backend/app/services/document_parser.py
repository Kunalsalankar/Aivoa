"""Document parsing service for complaint intake files."""

import io
import re
from email import policy
from email.parser import BytesParser

from PyPDF2 import PdfReader
from docx import Document


SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt", ".eml"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB


class DocumentParser:
    @staticmethod
    def validate_file(filename: str, size: int) -> None:
        ext = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
        if ext not in SUPPORTED_EXTENSIONS:
            raise ValueError(
                f"Unsupported file format '{ext}'. "
                f"Supported: {', '.join(SUPPORTED_EXTENSIONS)}"
            )
        if size > MAX_FILE_SIZE:
            raise ValueError(f"File exceeds maximum size of 10MB")

    @staticmethod
    def parse(content: bytes, filename: str) -> str:
        ext = "." + filename.rsplit(".", 1)[-1].lower()

        if ext == ".pdf":
            return DocumentParser._parse_pdf(content)
        elif ext == ".docx":
            return DocumentParser._parse_docx(content)
        elif ext == ".txt":
            return content.decode("utf-8", errors="replace")
        elif ext == ".eml":
            return DocumentParser._parse_eml(content)
        else:
            raise ValueError(f"Unsupported format: {ext}")

    @staticmethod
    def _parse_pdf(content: bytes) -> str:
        reader = PdfReader(io.BytesIO(content))
        pages = []
        for page in reader.pages:
            text = page.extract_text()
            if text:
                pages.append(text.strip())
        return "\n\n".join(pages)

    @staticmethod
    def _parse_docx(content: bytes) -> str:
        doc = Document(io.BytesIO(content))
        paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
        return "\n".join(paragraphs)

    @staticmethod
    def _parse_eml(content: bytes) -> str:
        msg = BytesParser(policy=policy.default).parsebytes(content)
        parts = []

        if msg["Subject"]:
            parts.append(f"Subject: {msg['Subject']}")
        if msg["From"]:
            parts.append(f"From: {msg['From']}")
        if msg["Date"]:
            parts.append(f"Date: {msg['Date']}")
        parts.append("")

        body = msg.get_body(preferencelist=("plain", "html"))
        if body:
            payload = body.get_content()
            if isinstance(payload, str):
                if body.get_content_type() == "text/html":
                    payload = re.sub(r"<[^>]+>", " ", payload)
                parts.append(payload.strip())

        return "\n".join(parts)


document_parser = DocumentParser()

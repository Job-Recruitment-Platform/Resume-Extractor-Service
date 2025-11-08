import fitz  # PyMuPDF
import io
from docx import Document
import logging

logger = logging.getLogger(__name__)


def extract_text_from_pdf_bytes(pdf_bytes: bytes) -> str:
    try:
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        texts = []
        for page in doc:
            page_text = page.get_text("text")  # plain text
            if page_text:
                texts.append(page_text)
        return "\n".join(texts)
    except Exception as e:
        logger.exception("Error extracting text from PDF: %s", e)
        # Fallback: try naive decode
        try:
            return pdf_bytes.decode("utf-8", errors="ignore")
        except Exception:
            return ""


def extract_text_from_docx_bytes(docx_bytes: bytes) -> str:
    try:
        with io.BytesIO(docx_bytes) as f:
            doc = Document(f)
            paragraphs = [p.text for p in doc.paragraphs if p.text]
            return "\n".join(paragraphs)
    except Exception as e:
        logger.exception("Error extracting text from DOCX: %s", e)
        try:
            return docx_bytes.decode("utf-8", errors="ignore")
        except Exception:
            return ""

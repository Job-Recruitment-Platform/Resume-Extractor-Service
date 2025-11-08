# app/main.py
import logging
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from app.model_loader import load_model
from app.utils import extract_text_from_pdf_bytes, extract_text_from_docx_bytes
from typing import Dict, List
import os

# ---- Logging setup ----
logging.basicConfig(
    level=os.environ.get("LOGLEVEL", "INFO"),
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)

# ---- FastAPI init ----
app = FastAPI(
    title="Resume NER Service",
    version="2.0",
    description="Extracts named entities (e.g., NAME, EMAIL, SKILLS, etc.) from resumes (PDF/DOCX/TXT)."
)

# ---- Load model at startup ----


@app.on_event("startup")
def startup_event():
    global nlp
    logger.info("Loading spaCy NER model...")
    try:
        nlp = load_model()
        logger.info("Model loaded successfully ✅")
    except Exception as e:
        logger.exception("❌ Failed to load model: %s", e)
        raise RuntimeError("Model loading failed") from e


@app.get("/")
def root():
    return {"message": "Resume NER service is running", "status": "ok"}


def group_entities_by_label(ents) -> Dict[str, List[str]]:
    grouped = {}
    for ent in ents:
        label = ent.label_
        text = ent.text.strip()
        if not text:
            continue
        grouped.setdefault(label, []).append(text)

    # remove duplicates while preserving order
    for label, values in grouped.items():
        seen, unique = set(), []
        for val in values:
            if val not in seen:
                unique.append(val)
                seen.add(val)
        grouped[label] = unique

    return grouped


@app.post("/extract")
async def extract(file: UploadFile = File(...)):
    """
    Accepts .pdf, .docx, or .txt files.
    Converts file -> text -> runs spaCy model to extract entities.
    Returns grouped entities.
    """
    if not file:
        raise HTTPException(status_code=400, detail="File is required")

    filename = (file.filename or "").lower()
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Empty file")

    # ---- Extract text ----
    try:
        if filename.endswith(".pdf"):
            text = extract_text_from_pdf_bytes(content)
        elif filename.endswith(".docx"):
            text = extract_text_from_docx_bytes(content)
        elif filename.endswith(".txt"):
            text = content.decode("utf-8", errors="ignore")
        else:
            raise HTTPException(
                status_code=400,
                detail="Unsupported file type. Allowed: .pdf, .docx, .txt"
            )
    except Exception as e:
        logger.exception("Text extraction failed: %s", e)
        raise HTTPException(status_code=422, detail="Text extraction failed")

    if not text.strip():
        raise HTTPException(
            status_code=422, detail="No readable text extracted")

    # ---- Run inference ----
    try:
        doc = nlp(text)
        entities = group_entities_by_label(doc.ents)
        logger.info("Extracted %d entity groups", len(entities))
        return JSONResponse(status_code=200, content={"entities": entities})
    except Exception as e:
        logger.exception("Model inference failed: %s", e)
        raise HTTPException(status_code=500, detail="Model inference failed")

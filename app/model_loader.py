import logging
import spacy
import os
from typing import Optional

logger = logging.getLogger(__name__)

MODEL_DIR = os.environ.get(
    "SPACY_MODEL_DIR", "/app/models/resume_extract_model_v2")

USE_GPU = os.environ.get("SPACY_USE_GPU", "0")

nlp: Optional[spacy.language.Language] = None


def load_model():
    global nlp
    if nlp is not None:
        return nlp
    
    # Auto-download model if not exists (fallback for runtime)
    if not os.path.exists(MODEL_DIR) or not os.listdir(MODEL_DIR):
        logger.warning("Model not found at %s, attempting download...", MODEL_DIR)
        try:
            from scripts.download_model import download_model
            download_model()
        except Exception as e:
            logger.error("Failed to download model: %s", e)
            raise RuntimeError("Model not available and download failed") from e

    logger.info("Loading spaCy model from: %s", MODEL_DIR)
    try:
        # If user wants GPU and spaCy+torch supports it, set device via spacy.require_gpu
        if USE_GPU == "1":
            try:
                spacy.require_gpu()
                logger.info("spaCy configured to use GPU")
            except Exception as e:
                logger.warning("Could not enable GPU for spaCy: %s", e)

        nlp = spacy.load(MODEL_DIR)
        logger.info("Model loaded. Pipeline components: %s", nlp.pipe_names)
        return nlp
    except Exception as e:
        logger.exception("Failed to load spaCy model: %s", e)
        raise

import os
import logging
from huggingface_hub import snapshot_download

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)


REPO_ID = os.environ.get("HF_REPO_ID", "Lezh1n/resume-ner-model")
MODEL_DIR = os.environ.get(
    "SPACY_MODEL_DIR", "/app/models/resume_extract_model_v2")


def download_model():
    """Download model from Hugging Face Hub if not exists"""
    if os.path.exists(MODEL_DIR) and os.listdir(MODEL_DIR):
        logger.info("✅ Model already exists at %s", MODEL_DIR)
        return MODEL_DIR

    logger.info("📥 Downloading model from Hugging Face Hub...")
    logger.info("   Repo: %s", REPO_ID)
    logger.info("   Target: %s", MODEL_DIR)

    try:
        # Create parent directory
        os.makedirs(os.path.dirname(MODEL_DIR), exist_ok=True)

        # Download entire model repo
        snapshot_download(
            repo_id=REPO_ID,
            local_dir=MODEL_DIR,
            local_dir_use_symlinks=False,
        )

        logger.info("✅ Model downloaded successfully!")
        return MODEL_DIR

    except Exception as e:
        logger.error("❌ Failed to download model: %s", e)
        raise


if __name__ == "__main__":
    download_model()

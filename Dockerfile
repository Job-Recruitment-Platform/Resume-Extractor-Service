# ================================================
# Stage 1: Builder
# ================================================
FROM python:3.10-slim AS builder

ENV DEBIAN_FRONTEND=noninteractive
WORKDIR /build

# Build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential gcc git \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

# Install dependencies including huggingface_hub
RUN pip install --no-cache-dir --upgrade pip setuptools wheel && \
    pip install --no-cache-dir torch==2.4.0+cpu --index-url https://download.pytorch.org/whl/cpu && \
    pip install --no-cache-dir -r requirements.txt


# ================================================
# Stage 2: Model Downloader
# ================================================
FROM python:3.10-slim AS downloader

WORKDIR /app

# Copy only necessary packages for downloading
COPY --from=builder /usr/local/lib/python3.10/site-packages /usr/local/lib/python3.10/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Copy download script
COPY scripts/download_model.py /app/scripts/download_model.py

# Set environment variables for download
ENV SPACY_MODEL_DIR=/app/models/resume_extract_model_v2
ENV HF_REPO_ID=Lezh1n/resume-ner-model

# Download model during build
RUN python /app/scripts/download_model.py


# ================================================
# Stage 3: Runtime
# ================================================
FROM python:3.10-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    DEBIAN_FRONTEND=noninteractive

WORKDIR /app

# Runtime dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl libgl1 libglib2.0-0 libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Copy installed packages from builder
COPY --from=builder /usr/local/lib/python3.10/site-packages /usr/local/lib/python3.10/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Copy application code
COPY app /app/app
COPY scripts /app/scripts

# Copy downloaded model from downloader stage
COPY --from=downloader /app/models /app/models

ENV SPACY_MODEL_DIR=/app/models/resume_extract_model_v2
ENV SPACY_USE_GPU=0

# Non-root user
RUN useradd -m -u 1000 appuser && \
    chown -R appuser:appuser /app
USER appuser

EXPOSE 8001

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8001", "--workers", "1"]
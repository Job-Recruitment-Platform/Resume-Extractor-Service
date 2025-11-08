A FastAPI-based REST service that extracts named entities (NAME, EMAIL, SKILLS, etc.) from resume files using a custom-trained spaCy NER model with RoBERTa transformer.

## Features

- 📄 **Multi-format Support**: Accepts PDF, DOCX, and TXT resume files
- 🤖 **Transformer-based NER**: Uses spaCy with RoBERTa-base for accurate entity extraction
- 🐳 **Docker-ready**: Multi-stage Dockerfile for optimized deployment
- ⚡ **Fast API**: Built with FastAPI for high performance and automatic API documentation
- 🔍 **Entity Grouping**: Automatically groups and deduplicates extracted entities by label

## Project Structure

```
├── app/
│   ├── main.py              # FastAPI application & endpoints
│   ├── model_loader.py      # spaCy model loading logic
│   └── utils.py             # Text extraction utilities (PDF/DOCX)
├── models/
│   └── resume_extract_model_v2/  # Custom trained spaCy NER model
│       ├── ner/             # NER component (TransitionBasedParser)
│       ├── transformer/     # RoBERTa transformer component
│       ├── vocab/           # Vocabulary and word vectors
│       ├── config.cfg       # Model configuration
│       └── meta.json        # Model metadata
├── Dockerfile               # Multi-stage Docker build
└── requirements.txt         # Python dependencies
```

## Tech Stack

- **Framework**: FastAPI 0.115.0, Uvicorn 0.29.0
- **NLP**: spaCy 3.8.2, spacy-transformers 1.3.9, transformers 4.49.0
- **ML**: PyTorch 2.4.0
- **File Processing**: PyMuPDF 1.24.9, python-docx 0.8.11

## API Endpoints

### `GET /`

Health check endpoint returning service status.

### `POST /extract`

Extracts named entities from uploaded resume files.

**Request**: Multipart form-data with file upload
**Supported formats**: `.pdf`, `.docx`, `.txt`
**Response**: JSON with grouped entities by label

## Quick Start

### Using Docker

```bash
# Build the image
docker build -t resume-ner .

# Run the container
docker run -p 8001:8001 resume-ner
```

### Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run the service
uvicorn app.main:app --host 0.0.0.0 --port 8001
```

## Environment Variables

- `SPACY_MODEL_DIR`: Path to spaCy model directory (default: `/app/models/resume_extract_model_v2`)
- `SPACY_USE_GPU`: Enable GPU support - `"1"` or `"0"` (default: `"0"`)
- `LOGLEVEL`: Logging level (default: `"INFO"`)

## Model Architecture

### Overview

The `resume_extract_model_v2` is a custom-trained spaCy pipeline that combines a **RoBERTa transformer** with a **TransitionBasedParser** for Named Entity Recognition (NER). This architecture leverages the power of transformer-based contextual embeddings for accurate entity extraction from resume documents.

### Pipeline Components

1. **Transformer Component** (`roberta-base`)
   - Pre-trained RoBERTa model from Hugging Face (`roberta-base`)
   - Provides contextualized token embeddings (768 dimensions)
   - Uses a TransformerListener to pass embeddings to downstream components
   - Optimized for CPU/GPU inference with configurable batch sizes

2. **NER Component** (`TransitionBasedParser`)
   - Transition-based parser architecture for entity recognition
   - Uses transformer embeddings via `TransformerListener`
   - Trained to identify resume-specific entities such as:
     - **NAME**: Candidate names
     - **EMAIL**: Email addresses
     - **PHONE**: Phone numbers
     - **SKILLS**: Technical and soft skills
     - **EDUCATION**: Degrees, institutions, certifications
     - **EXPERIENCE**: Job titles, companies, work descriptions
     - **LOCATION**: Cities, countries
     - And other resume-relevant entities

3. **Vocabulary & Tokenization**
   - Custom vocabulary built from resume training data
   - Includes word vectors for enhanced semantic understanding
   - Optimized tokenization for resume-specific terminology

### Model Specifications

- **Base Model**: `roberta-base` (125M parameters)
- **Framework**: spaCy 3.8.2 + spacy-transformers 1.3.9
- **Input**: Raw text (automatically tokenized)
- **Output**: Named entities with labels and character spans
- **Context Window**: Up to 512 tokens (RoBERTa limitation)
- **Precision**: High accuracy on resume-specific entity types through fine-tuning

### Training Details

The model was fine-tuned on a curated dataset of resume documents with:
- Annotated entities for various resume sections
- Transfer learning from RoBERTa's pre-trained weights
- Transition-based parsing strategy for efficient entity extraction
- Optimized for both precision and recall on resume entities

### Performance Characteristics

- **Memory Footprint**: ~500MB (model weights)
- **Inference Speed**: ~1-3 seconds per resume (CPU), faster on GPU
- **Accuracy**: Optimized for resume documents (domain-specific training)
- **Robustness**: Handles various resume formats and layouts after text extraction

## Usage Example

```bash
curl -X POST "http://localhost:8001/extract" \
  -F "file=@resume.pdf"
```

**Response**:

```json
{
  "entities": {
    "NAME": ["John Doe"],
    "EMAIL": ["john.doe@example.com"],
    "PHONE": ["+1-234-567-8900"],
    "SKILLS": ["Python", "Machine Learning", "Docker", "FastAPI"],
    "EDUCATION": ["B.S. Computer Science", "Stanford University"],
    "EXPERIENCE": ["Senior Software Engineer", "Tech Corp"]
  }
}
```

## Model Configuration

The model's behavior can be customized via `models/resume_extract_model_v2/config.cfg`, including:
- Transformer model selection
- NER parser hyperparameters
- Training configuration
- Pipeline component settings

## License

This project is designed for resume parsing and NER extraction tasks.
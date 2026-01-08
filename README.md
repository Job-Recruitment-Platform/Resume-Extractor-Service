# 📄 Resume Extractor Service

Dịch vụ REST API trích xuất thông tin từ CV sử dụng mô hình NER (Named Entity Recognition) dựa trên RoBERTa transformer.

## 📋 Tổng quan

Đây là dịch vụ AI/ML chuyên biệt để trích xuất các thực thể có tên (Named Entities) từ file CV như: tên, email, số điện thoại, kỹ năng, học vấn, kinh nghiệm làm việc... Dịch vụ sử dụng mô hình spaCy được fine-tune với RoBERTa-base transformer để đạt độ chính xác cao trên các loại CV khác nhau.

## ✨ Tính năng

- 📄 **Hỗ trợ đa định dạng**: Xử lý file PDF, DOCX và TXT
- 🤖 **NER dựa trên Transformer**: Sử dụng spaCy với RoBERTa-base cho trích xuất thực thể chính xác
- 🐳 **Sẵn sàng Docker**: Dockerfile multi-stage tối ưu cho deployment
- ⚡ **API hiệu năng cao**: Xây dựng với FastAPI, tự động sinh tài liệu API
- 🔍 **Nhóm thực thể**: Tự động nhóm và loại bỏ trùng lặp các thực thể theo nhãn

## 🏷️ Các loại thực thể trích xuất

| Nhãn | Mô tả | Ví dụ |
|------|-------|-------|
| `NAME` | Tên ứng viên | Nguyễn Văn A |
| `EMAIL` | Địa chỉ email | example@gmail.com |
| `PHONE` | Số điện thoại | +84-123-456-789 |
| `SKILLS` | Kỹ năng kỹ thuật và mềm | Python, Docker, FastAPI |
| `EDUCATION` | Bằng cấp, trường học, chứng chỉ | Cử nhân CNTT, ĐH Bách Khoa |
| `EXPERIENCE` | Chức danh, công ty, mô tả công việc | Senior Software Engineer |
| `LOCATION` | Thành phố, quốc gia | Hà Nội, Việt Nam |

## 📁 Cấu trúc dự án

```
├── app/
│   ├── main.py              # FastAPI application & endpoints
│   ├── model_loader.py      # Logic load mô hình spaCy
│   └── utils.py             # Tiện ích trích xuất text (PDF/DOCX)
├── models/
│   └── resume_extract_model_v2/  # Mô hình NER đã train
│       ├── ner/             # NER component (TransitionBasedParser)
│       ├── transformer/     # RoBERTa transformer component
│       ├── vocab/           # Vocabulary và word vectors
│       ├── config.cfg       # Cấu hình mô hình
│       └── meta.json        # Metadata mô hình
├── scripts/                 # Scripts hỗ trợ
├── Dockerfile               # Docker build multi-stage
├── docker-compose.yml       # Docker Compose config
└── requirements.txt         # Python dependencies
```

## 🛠️ Công nghệ sử dụng

| Thành phần | Công nghệ | Phiên bản |
|------------|-----------|-----------|
| **Framework** | FastAPI | 0.115.0 |
| **ASGI Server** | Uvicorn | 0.29.0 |
| **NLP** | spaCy | 3.8.2 |
| **Transformers** | spacy-transformers | 1.3.9 |
| **LLM** | Hugging Face transformers | 4.49.0 |
| **Deep Learning** | PyTorch | 2.4.0 |
| **PDF Processing** | PyMuPDF | 1.24.9 |
| **DOCX Processing** | python-docx | 0.8.11 |

## 🏗️ Kiến trúc mô hình

### Tổng quan

Mô hình `resume_extract_model_v2` là pipeline spaCy được fine-tune, kết hợp **RoBERTa transformer** với **TransitionBasedParser** cho NER.

```
┌─────────────────────────────────────────────────────────┐
│                     Input Text                           │
└────────────────────────┬────────────────────────────────┘
                         ▼
┌─────────────────────────────────────────────────────────┐
│              RoBERTa Transformer                         │
│         (Contextualized Embeddings - 768 dim)           │
└────────────────────────┬────────────────────────────────┘
                         ▼
┌─────────────────────────────────────────────────────────┐
│            TransitionBasedParser (NER)                   │
│        (Transition-based Entity Recognition)             │
└────────────────────────┬────────────────────────────────┘
                         ▼
┌─────────────────────────────────────────────────────────┐
│                  Named Entities                          │
│    NAME, EMAIL, PHONE, SKILLS, EDUCATION, EXPERIENCE    │
└─────────────────────────────────────────────────────────┘
```

### Thành phần pipeline

1. **Transformer Component** (`roberta-base`)
   - Mô hình RoBERTa pre-trained từ Hugging Face
   - Cung cấp contextualized token embeddings (768 chiều)
   - Sử dụng TransformerListener để truyền embeddings cho components downstream
   - Tối ưu cho CPU/GPU inference với batch sizes có thể cấu hình

2. **NER Component** (`TransitionBasedParser`)
   - Kiến trúc transition-based parser cho nhận dạng thực thể
   - Sử dụng transformer embeddings qua `TransformerListener`
   - Đã train để nhận dạng các thực thể đặc thù trong CV

3. **Vocabulary & Tokenization**
   - Vocabulary tùy chỉnh được xây dựng từ dữ liệu CV
   - Bao gồm word vectors cho semantic understanding tốt hơn
   - Tokenization tối ưu cho thuật ngữ chuyên ngành CV

### Thông số mô hình

- **Base Model**: `roberta-base` (125M parameters)
- **Framework**: spaCy 3.8.2 + spacy-transformers 1.3.9
- **Input**: Raw text (tự động tokenized)
- **Output**: Named entities với labels và character spans
- **Context Window**: Tối đa 512 tokens (giới hạn RoBERTa)
- **Memory Footprint**: ~500MB (model weights)
- **Inference Speed**: ~1-3 giây/CV (CPU), nhanh hơn trên GPU

## 📡 API Endpoints

### `GET /`

Health check endpoint trả về trạng thái dịch vụ.

**Response:**
```json
{
  "status": "healthy",
  "model_loaded": true
}
```

### `POST /extract`

Trích xuất named entities từ file CV được upload.

**Request:** Multipart form-data với file upload

**Định dạng hỗ trợ:** `.pdf`, `.docx`, `.txt`

**Response:**
```json
{
  "entities": {
    "NAME": ["Nguyễn Văn A"],
    "EMAIL": ["nguyenvana@example.com"],
    "PHONE": ["+84-123-456-789"],
    "SKILLS": ["Python", "Machine Learning", "Docker", "FastAPI"],
    "EDUCATION": ["Cử nhân Công nghệ thông tin", "Đại học Bách Khoa"],
    "EXPERIENCE": ["Senior Software Engineer", "Tech Company"]
  }
}
```

## 🚀 Khởi chạy

### Yêu cầu

- Python 3.10+
- Docker & Docker Compose (tùy chọn)
- ~2GB RAM (cho mô hình transformer)

### Sử dụng Docker (Khuyến nghị)

1. **Build image**
   ```bash
   docker build -t resume-extractor .
   ```

2. **Chạy container**
   ```bash
   docker run -p 8001:8001 resume-extractor
   ```

3. **Hoặc sử dụng Docker Compose**
   ```bash
   docker-compose up -d
   ```

   Service sẽ chạy tại: `http://localhost:8001`

### Chạy local (Development)

1. **Tạo virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   # hoặc
   .\venv\Scripts\activate   # Windows
   ```

2. **Cài đặt dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Chạy service**
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8001
   ```

4. **Truy cập API docs** tại [http://localhost:8001/docs](http://localhost:8001/docs)

## ⚙️ Biến môi trường

| Biến | Mô tả | Mặc định |
|------|-------|----------|
| `SPACY_MODEL_DIR` | Đường dẫn thư mục mô hình spaCy | `/app/models/resume_extract_model_v2` |
| `SPACY_USE_GPU` | Bật GPU support (`"1"` hoặc `"0"`) | `"0"` |
| `LOGLEVEL` | Mức logging | `"INFO"` |

## 💻 Ví dụ sử dụng

### cURL

```bash
curl -X POST "http://localhost:8001/extract" \
  -F "file=@resume.pdf"
```

### Python

```python
import requests

with open("resume.pdf", "rb") as f:
    response = requests.post(
        "http://localhost:8001/extract",
        files={"file": f}
    )
    
entities = response.json()["entities"]
print(f"Tên: {entities.get('NAME', [])}")
print(f"Email: {entities.get('EMAIL', [])}")
print(f"Kỹ năng: {entities.get('SKILLS', [])}")
```

## 🔧 Cấu hình mô hình

Hành vi mô hình có thể tùy chỉnh qua `models/resume_extract_model_v2/config.cfg`:

- Lựa chọn transformer model
- Hyperparameters cho NER parser
- Cấu hình training
- Pipeline component settings

## 📊 Hiệu suất

| Metric | Giá trị |
|--------|---------|
| **Memory Usage** | ~500MB |
| **Inference Time (CPU)** | 1-3 giây/CV |
| **Inference Time (GPU)** | <1 giây/CV |
| **Accuracy** | Tối ưu cho CV tiếng Việt và tiếng Anh |

## 🏗️ Tích hợp hệ thống

```
┌──────────────────┐     ┌─────────────────────┐
│   Backend API    │────▶│  Resume Extractor   │
│  (Spring Boot)   │     │     (FastAPI)       │
└──────────────────┘     └──────────┬──────────┘
                                    │
                         ┌──────────▼──────────┐
                         │    spaCy + RoBERTa  │
                         │    (NER Model)      │
                         └─────────────────────┘
```

## 📄 License

Dự án được thiết kế cho các tác vụ phân tích CV và trích xuất NER.
# General-Purpose Enterprise RAG Chatbot

## Prerequisites

Install:

* Python 3.10+
* Node.js
* MySQL Server
* Ollama

---

## Backend Setup

```bash
python -m venv .venv
```

Activate environment:

```bash
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

## Database Setup

Create a MySQL database.

Update database credentials in the configuration file.

Create required tables:

```bash
python backend/database/schema_manager.py
```

---

## Ollama Setup

Pull the required model:

Start Ollama:

```bash
ollama serve
```

---

## Document Ingestion

Place PDF documents inside subject-specific folders under:

backend/data/
Build the vector index:

python -m build_vector_index

The ingestion pipeline performs:

PDF Extraction
PII Masking
Semantic Chunking
Metadata Storage (MySQL)
Embedding Generation
FAISS Index Creation

Generated indexes are stored in:

generated_index/faiss/

---

## Start Backend

```bash
uvicorn backend.main:app --reload
```

Backend URL:

```text
http://localhost:8000
```

---

## Start Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend URL:

```text
http://localhost:5173
```

---

## Project Startup Order

1. Install prerequisites
2. Create MySQL database
3. Run `schema_manager.py`
4. Start Ollama
5. Ingest documents
6. Start Backend
7. Start Frontend

---

## Adding New Documents

1. Run document ingestion
2. Verify FAISS index generation
3. Verify metadata storage
4. Restart backend if required

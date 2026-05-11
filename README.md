# Legal Document Reasoning Engine

A local AI-powered tool for analyzing and querying legal documents. It supports version comparison, clause retrieval, and conversational Q&A over document content.

---

## What It Does

The engine supports three modes of interaction:

1. **Compare** — Compare two versions of a document side by side and identify clauses that were added, removed, or modified.
2. **Retrieve** — Fetch a specific clause from a specific document version.
3. **Ask** — Ask natural language questions about your documents. Supports follow-up questions with conversation history.

---

## Project Structure

```
Legal Document Reasoning Engine/
├── legal_ai/
│   ├── core/
│   │   ├── classifier.py        # Detects query intent
│   │   ├── comparison_engine.py # Compares document versions
│   │   ├── query_handler.py     # Routes queries to the right engine
│   │   ├── retrieval_engine.py  # Fetches specific clauses
│   │   ├── semantic_search.py   # Embedding-based search
│   │   └── llm_engine.py        # LLM layer for Q&A (Ollama/llama3)
│   ├── data/
│   │   └── NDA/                 # Place PDF documents here
│   ├── db/
│   │   ├── legal_ai.db          # SQLite database (auto-generated)
│   │   ├── models.py            # Database initialization
│   │   └── schema.sql           # Database schema
│   ├── Ingestion/
│   │   ├── clause_splitter.py   # Splits PDF text into clauses
│   │   ├── embeddings.py        # Generates clause embeddings
│   │   ├── ingest.py            # Ingestion pipeline entry point
│   │   └── normalizer.py        # Normalizes clause types
│   └── app.py                   # Streamlit UI
```

---

## Setup and Installation

**Prerequisites**
- Python 3.9+
- [Ollama](https://ollama.com) installed and running locally with llama3

**1. Clone the repository**
```bash
git clone https://github.com/swalinimarym/legal-document-reasoning-engine.git
cd legal-document-reasoning-engine
```

**2. Create and activate virtual environment**
```bash
python -m venv .venv

# Mac/Linux
source .venv/bin/activate

# Windows
.venv\Scripts\activate
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Pull llama3 model**
```bash
ollama pull llama3
```

**5. Initialize the database**
```bash
python legal_ai/db/models.py
```

---

## How to Ingest Documents

Place your PDF documents inside `legal_ai/data/<group_name>/`.

**Naming convention:** Files must follow the pattern `<GROUP>_<version>.pdf`
```
legal_ai/data/NDA/NDA_v1.pdf
legal_ai/data/NDA/NDA_v2.pdf
```

Then run the ingestion pipeline:
```bash
python legal_ai/Ingestion/ingest.py
```

This extracts text, splits into clauses, generates embeddings, and stores everything in the database.

---

## How to Run the App

```bash
streamlit run legal_ai/app.py
```

---

## Usage Examples

### 🔵 Compare two versions
Use keywords: `compare`, `difference`, `changed`, `vs`
```
compare NDA confidentiality v1 and v2
what changed in NDA between v1 and v2
difference in NDA liability v1 vs v2
```

### 🟢 Retrieve a specific clause
Specify the clause type and version:
```
show NDA confidentiality clause v1
get termination clause from NDA v2
NDA governing law v1
```

### 🟡 Ask a question (conversational)
Ask anything in natural language — no version needed:
```
what are my confidentiality obligations?
can a contractor access sensitive information?
what happens if confidential data is leaked?
```
Follow-up questions are supported in this mode.

---

## Notes

- Input files must follow the naming convention `<GROUP>_<version>.pdf` (e.g. `NDA_v1.pdf`, `NDA_v2.pdf`)
- **Input PDFs used in this project are synthetic documents** generated for testing purposes. They have clean, numbered clause headers (e.g. `1. Definitions`, `2. Confidentiality`). Real-world legal documents with inconsistent formatting may require changes to the clause splitting logic in `Ingestion/clause_splitter.py`
- The database and PDF files are excluded from the repository
- Conversational history is maintained per session for Q&A mode only
- Comparison and retrieval require explicit version labels

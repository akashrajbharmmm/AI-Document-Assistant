# AI Document Assistant

Upload a PDF or TXT file (or paste text), get an AI summary, and chat with the document using RAG.
Answers come only from the document and show the source page and snippet.

## Features

- Upload PDF/TXT or paste plain text
- Structured summary: overview, important points, key takeaways, definitions, section-wise summary
- RAG question answering with source pages and snippets
- Says "not found" when the answer is not in the document
- Conversational chat with follow-up questions (chat history)
- Explain button for every answer (Beginner / Intermediate / Technical)
- Clear chat, fresh summary, loading and error states, responsive UI

## Tech stack

| Layer | Tools |
|---|---|
| LLM | Google Gemini, LangChain, langchain-google-genai |
| Structured output | Pydantic (`with_structured_output`) |
| Documents | PyPDFLoader, TextLoader, RecursiveCharacterTextSplitter |
| Vector DB | FAISS with Google Generative AI embeddings |
| Backend | Python, FastAPI |
| Frontend | React (Vite), Tailwind CSS |

## How it works

```
Upload -> Load -> Split into chunks -> Embeddings -> FAISS            (once per document)
Question -> Condense with chat history -> Retrieve top chunks -> Gemini -> Answer + sources
Document -> Map-reduce summarization -> Structured summary (Pydantic)
```

- Large documents are summarized with map-reduce (summarize parts, then combine).
- Follow-up questions are rewritten into standalone questions before retrieval.
- Gemini calls retry automatically and can fall back to a second model.

## Project structure

```
document-assistant/
├── backend/
│   ├── app/
│   │   ├── main.py          # FastAPI app, CORS, routers
│   │   ├── config.py        # environment settings
│   │   ├── routes/          # documents.py, chat.py
│   │   ├── services/        # loader, splitter, vector store, rag, chat, summarizer, explainer
│   │   ├── prompts/         # prompt templates
│   │   └── schemas/         # Pydantic models
│   ├── data/                # uploads, FAISS indexes, registry (git-ignored)
│   └── requirements.txt
└── frontend/
    └── src/
        ├── api.js           # all backend calls
        ├── App.jsx
        └── components/      # Sidebar, UploadBox, SummaryPanel, ChatPanel, ExplainBox
```

## Setup

### 1. Backend

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Create `backend/.env` from `.env.example` and add your key from https://aistudio.google.com/apikey

```powershell
uvicorn app.main:app --reload --port 8000
```

API docs: http://localhost:8000/docs

### 2. Frontend (second terminal)

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

## API

| Method | URL | Purpose |
|---|---|---|
| POST | `/api/documents/upload` | Upload PDF/TXT |
| POST | `/api/documents/text` | Paste text |
| GET | `/api/documents` | List documents |
| DELETE | `/api/documents/{doc_id}` | Delete document |
| POST | `/api/documents/{doc_id}/summary?fresh=` | Get or regenerate summary |
| POST | `/api/chat` | Ask a question (with history) |
| POST | `/api/explain` | Explain an answer at a chosen level |
| DELETE | `/api/chat/{doc_id}/{session_id}` | Clear chat history |

## Limitations

- Chat history is stored in server memory and is lost on restart.
- Scanned (image-only) PDFs are not supported (no OCR).
- Single user, no authentication.
- Free-tier Gemini quotas can cause temporary 429/503 errors.

## Ideas for the future

Streaming answers, OCR for scanned PDFs, multi-document chat, user accounts with a database.
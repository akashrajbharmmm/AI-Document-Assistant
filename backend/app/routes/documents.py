import uuid
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.config import MAX_FILE_SIZE_MB, UPLOAD_DIR
from app.schemas.api import TextUploadRequest
from app.services import registry
from app.services.document_loader import (
    SUPPORTED_EXTENSIONS,
    DocumentLoadError,
    get_document_info,
    load_document,
    load_text,
)
from app.services.summarizer import SummarizerError, summarize_document
from app.services.text_splitter import split_documents
from app.services.vector_store import VectorStoreError, create_vector_store

router = APIRouter(prefix="/api/documents", tags=["documents"])


def _index_document(doc_id: str, docs) -> dict:
    """Common pipeline: chunk -> embed -> FAISS -> registry mein save."""
    chunks = split_documents(docs)
    create_vector_store(chunks, doc_id)
    info = get_document_info(docs)
    info["chunks"] = len(chunks)
    return registry.add_document(doc_id, info)


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    ext = Path(file.filename or "").suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        raise HTTPException(400, "Only PDF and TXT files are supported.")

    content = await file.read()
    if not content:
        raise HTTPException(400, "The uploaded file is empty.")
    if len(content) > MAX_FILE_SIZE_MB * 1024 * 1024:
        raise HTTPException(413, f"File is larger than {MAX_FILE_SIZE_MB} MB.")

    doc_id = uuid.uuid4().hex[:12]
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    saved_path = UPLOAD_DIR / f"{doc_id}{ext}"
    saved_path.write_bytes(content)

    try:
        docs = load_document(saved_path)
        # Sidebar mein asli file ka naam dikhe, uuid wala nahi
        for d in docs:
            d.metadata["source"] = file.filename
        return _index_document(doc_id, docs)
    except DocumentLoadError as e:
        saved_path.unlink(missing_ok=True)
        raise HTTPException(400, str(e))
    except VectorStoreError as e:
        saved_path.unlink(missing_ok=True)
        raise HTTPException(502, str(e))


@router.post("/text")
def upload_text(body: TextUploadRequest):
    doc_id = uuid.uuid4().hex[:12]
    try:
        docs = load_text(body.text, body.name)
        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        (UPLOAD_DIR / f"{doc_id}.txt").write_text(body.text.strip(), encoding="utf-8")
        return _index_document(doc_id, docs)
    except DocumentLoadError as e:
        raise HTTPException(400, str(e))
    except VectorStoreError as e:
        raise HTTPException(502, str(e))


@router.get("")
def list_documents():
    return registry.list_documents()


@router.delete("/{doc_id}")
def delete_document(doc_id: str):
    if not registry.delete_document(doc_id):
        raise HTTPException(404, "Document not found.")
    return {"deleted": doc_id}


@router.post("/{doc_id}/summary")
def get_summary(doc_id: str, fresh: bool = False):
    """fresh=false: saved summary do (agar hai). fresh=true: naya summary banao."""
    record = registry.get_document(doc_id)
    if not record:
        raise HTTPException(404, "Document not found.")

    if record["summary"] and not fresh:
        return record["summary"]

    # Summary ke liye original text chahiye, isliye file dobara load hoti hai
    try:
        matches = list(UPLOAD_DIR.glob(f"{doc_id}.*"))
        if matches:
            docs = load_document(matches[0])
            for d in docs:
                d.metadata["source"] = record["name"]
        else:
            raise HTTPException(
                404, "Original text not available for summary. Re-upload the document."
            )
        summary = summarize_document(docs).model_dump()
    except DocumentLoadError as e:
        raise HTTPException(400, str(e))
    except SummarizerError as e:
        raise HTTPException(502, str(e))

    registry.save_summary(doc_id, summary)
    return summary
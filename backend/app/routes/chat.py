from fastapi import APIRouter, HTTPException

from app.schemas.api import ChatRequest, ExplainRequest
from app.services import registry
from app.services.chat import chat_with_document, clear_history
from app.services.explainer import ExplainError, explain_answer
from app.services.rag import RAGError
from app.services.vector_store import VectorStoreError

router = APIRouter(prefix="/api", tags=["chat"])


def _require_document(doc_id: str) -> None:
    if not registry.get_document(doc_id):
        raise HTTPException(404, "Document not found.")

@router.post("/chat")
def chat(body: ChatRequest):
    _require_document(body.doc_id)
    try:
        return chat_with_document(
            body.doc_id, f"{body.doc_id}:{body.session_id}", body.question
        )
    except (RAGError, VectorStoreError) as e:
        raise HTTPException(502, str(e))


@router.post("/explain")
def explain(body: ExplainRequest):
    _require_document(body.doc_id)
    try:
        result = explain_answer(body.doc_id, body.question, body.answer, body.level)
        return result.model_dump()
    except ExplainError as e:
        raise HTTPException(400, str(e))
    except (RAGError, VectorStoreError) as e:
        raise HTTPException(502, str(e))


@router.delete("/chat/{doc_id}/{session_id}")
def clear_chat(doc_id: str, session_id: str):
    clear_history(f"{doc_id}:{session_id}")
    return {"cleared": True}
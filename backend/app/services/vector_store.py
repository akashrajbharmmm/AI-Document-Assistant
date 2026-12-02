from pathlib import Path
from langchain_core.documents import Document
from langchain_community.vectorstores import FAISS
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from app.config import GOOGLE_API_KEY, EMBEDDING_MODEL, VECTORSTORE_DIR


class VectorStoreError(Exception):
    pass


def get_embeddings() -> GoogleGenerativeAIEmbeddings:
    if not GOOGLE_API_KEY:
        raise VectorStoreError("GOOGLE_API_KEY is missing. Check your .env file.")
    return GoogleGenerativeAIEmbeddings(
        model=f"models/{EMBEDDING_MODEL}",
        google_api_key=GOOGLE_API_KEY,
    )


def create_vector_store(chunks: list[Document], doc_id: str) -> FAISS:
    """Chunks ke embeddings banata hai, FAISS mein dalta hai, aur disk pe save karta hai."""
    if not chunks:
        raise VectorStoreError("No chunks to index.")
    try:
        store = FAISS.from_documents(chunks, get_embeddings())
    except Exception as e:
        raise VectorStoreError(f"Embedding/indexing failed: {e}") from e

    save_path = VECTORSTORE_DIR / doc_id
    save_path.mkdir(parents=True, exist_ok=True)
    store.save_local(str(save_path))
    return store


def load_vector_store(doc_id: str) -> FAISS:
    """Disk se saved FAISS index wapas load karta hai."""
    path = VECTORSTORE_DIR / doc_id
    if not (path / "index.faiss").exists():
        raise VectorStoreError(f"No vector store found for document '{doc_id}'.")
    return FAISS.load_local(
        str(path), get_embeddings(), allow_dangerous_deserialization=True
    )
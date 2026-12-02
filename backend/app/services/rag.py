from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI

from app.config import GOOGLE_API_KEY, GEMINI_MODEL, GEMINI_FALLBACK_MODEL
from app.prompts.qa_prompt import qa_prompt
from app.services.vector_store import load_vector_store


class RAGError(Exception):
    pass


# def get_llm() -> ChatGoogleGenerativeAI:
#     if not GOOGLE_API_KEY:
#         raise RAGError("GOOGLE_API_KEY is missing. Check your .env file.")
#     return ChatGoogleGenerativeAI(
#         model=GEMINI_MODEL,
#         google_api_key=GOOGLE_API_KEY,
#         temperature=0,
#     )

def _build_llm(model_name: str) -> ChatGoogleGenerativeAI:
    return ChatGoogleGenerativeAI(
        model=model_name,
        google_api_key=GOOGLE_API_KEY,
        temperature=0,
        max_retries=3,
        timeout=60,
    )


def get_llm(with_fallback: bool = True):
    if not GOOGLE_API_KEY:
        raise RAGError("GOOGLE_API_KEY is missing. Check your .env file.")

    primary = _build_llm(GEMINI_MODEL)
    if with_fallback and GEMINI_FALLBACK_MODEL:
        return primary.with_fallbacks([_build_llm(GEMINI_FALLBACK_MODEL)])
    return primary


def format_context(docs: list[Document]) -> str:
    """Chunks ko ek text mein jodta hai, har chunk ke upar source label ke saath."""
    parts = []
    for d in docs:
        label = f"[Source: {d.metadata.get('source')}, Page {d.metadata.get('page')}]"
        parts.append(f"{label}\n{d.page_content}")
    return "\n\n---\n\n".join(parts)


def answer_question(doc_id: str, question: str, k: int = 4) -> dict:
    """Question -> retrieve top-k chunks -> Gemini -> answer + sources."""
    if not question or not question.strip():
        raise RAGError("Question is empty.")

    try:
        store = load_vector_store(doc_id)
        retriever = store.as_retriever(search_kwargs={"k": k})
        docs = retriever.invoke(question)

        chain = qa_prompt | get_llm() | StrOutputParser()
        answer = chain.invoke(
            {"context": format_context(docs), "question": question}
        )
    except RAGError:
        raise
    except Exception as e:
        raise RAGError(f"Failed to generate answer: {e}") from e

    sources = [
        {
            "source": d.metadata.get("source"),
            "page": d.metadata.get("page"),
            "chunk_id": d.metadata.get("chunk_id"),
            "snippet": d.page_content[:300],
        }
        for d in docs
    ]
    return {"answer": answer, "sources": sources}
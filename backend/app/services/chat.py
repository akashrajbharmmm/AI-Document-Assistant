from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.output_parsers import StrOutputParser

from app.prompts.chat_prompt import condense_prompt, chat_qa_prompt
from app.prompts.qa_prompt import NOT_FOUND_MESSAGE
from app.services.rag import RAGError, get_llm, format_context
from app.services.vector_store import load_vector_store

MAX_HISTORY_MESSAGES = 10  # LLM ko sirf last 10 messages (5 Q&A) bhejte hain

# session_id -> uski chat history
_histories: dict[str, InMemoryChatMessageHistory] = {}


def get_history(session_id: str) -> InMemoryChatMessageHistory:
    if session_id not in _histories:
        _histories[session_id] = InMemoryChatMessageHistory()
    return _histories[session_id]


def clear_history(session_id: str) -> None:
    _histories.pop(session_id, None)


def chat_with_document(doc_id: str, session_id: str, question: str, k: int = 4) -> dict:
    """History ke saath RAG: condense -> retrieve -> answer -> history update."""
    if not question or not question.strip():
        raise RAGError("Question is empty.")

    history = get_history(session_id)
    past = history.messages[-MAX_HISTORY_MESSAGES:]

    try:
        llm = get_llm()

        # 1. Follow-up ho to standalone question banao (pehle sawal pe ye step skip)
        standalone = question
        if past:
            standalone = (
                (condense_prompt | llm | StrOutputParser())
                .invoke({"chat_history": past, "question": question})
                .strip()
            )

        # 2. Standalone question se chunks retrieve karo
        store = load_vector_store(doc_id)
        docs = store.as_retriever(search_kwargs={"k": k}).invoke(standalone)

        # 3. Context + history + original question se answer
        answer = (chat_qa_prompt | llm | StrOutputParser()).invoke(
            {
                "context": format_context(docs),
                "chat_history": past,
                "question": question,
            }
        )
    except RAGError:
        raise
    except Exception as e:
        raise RAGError(f"Chat failed: {e}") from e

    # 4. Sirf success hone par history mein save karo
    history.add_user_message(question)
    history.add_ai_message(answer)

    # Answer "not found" ho to sources mat dikhao
    if NOT_FOUND_MESSAGE in answer:
        sources = []
    else:
        sources = [
            {
                "source": d.metadata.get("source"),
                "page": d.metadata.get("page"),
                "chunk_id": d.metadata.get("chunk_id"),
                "snippet": d.page_content[:300],
            }
            for d in docs
        ]

    return {"answer": answer, "sources": sources, "standalone_question": standalone}
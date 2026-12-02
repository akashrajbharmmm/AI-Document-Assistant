from langchain_core.documents import Document

from app.config import GEMINI_FALLBACK_MODEL
from app.prompts.explain_prompt import explain_prompt, LEVEL_INSTRUCTIONS
from app.prompts.qa_prompt import NOT_FOUND_MESSAGE
from app.schemas.explain import Explanation
from app.services.rag import RAGError, get_llm, _build_llm, format_context
from app.services.vector_store import load_vector_store


class ExplainError(Exception):
    pass


def _structured_llm():
    """Structured output wala LLM, fallback model ke saath (summarizer jaisa)."""
    primary = get_llm(with_fallback=False).with_structured_output(Explanation)
    if GEMINI_FALLBACK_MODEL:
        fallback = _build_llm(GEMINI_FALLBACK_MODEL).with_structured_output(Explanation)
        return primary.with_fallbacks([fallback])
    return primary


def explain_answer(doc_id: str, question: str, answer: str, level: str = "beginner") -> Explanation:
    if level not in LEVEL_INSTRUCTIONS:
        raise ExplainError(f"Invalid level '{level}'. Choose: {', '.join(LEVEL_INSTRUCTIONS)}")
    if not answer or not answer.strip():
        raise ExplainError("Answer is empty.")
    if NOT_FOUND_MESSAGE in answer:
        raise ExplainError("Nothing to explain: the answer was not found in the document.")

    try:
        # Question + answer dono se search, taaki sahi context mile
        store = load_vector_store(doc_id)
        docs: list[Document] = store.as_retriever(search_kwargs={"k": 4}).invoke(
            f"{question}\n{answer}"
        )

        chain = explain_prompt | _structured_llm()
        return chain.invoke(
            {
                "level_instructions": LEVEL_INSTRUCTIONS[level],
                "context": format_context(docs),
                "question": question,
                "answer": answer,
            }
        )
    except (RAGError, ExplainError):
        raise
    except Exception as e:
        raise ExplainError(f"Explain failed: {e}") from e
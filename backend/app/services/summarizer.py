from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.prompts.summary_prompt import map_prompt, final_prompt
from app.schemas.summary import DocumentSummary
from app.services.rag import get_llm

SMALL_DOC_LIMIT = 12000   # itne characters tak seedha ek call mein
MAP_CHUNK_SIZE = 8000     # map step ke har hisse ka size


class SummarizerError(Exception):
    pass


def summarize_document(docs: list[Document]) -> DocumentSummary:
    full_text = "\n\n".join(
        f"[Page {d.metadata.get('page')}]\n{d.page_content}" for d in docs
    )
    if not full_text.strip():
        raise SummarizerError("Document is empty.")

    try:
        llm = get_llm()
        structured_llm = llm.with_structured_output(DocumentSummary)

        # Chhota document: ek hi call
        if len(full_text) <= SMALL_DOC_LIMIT:
            return (final_prompt | structured_llm).invoke({"text": full_text})

        # Bada document: MAP -> REDUCE
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=MAP_CHUNK_SIZE, chunk_overlap=300
        )
        parts = splitter.split_text(full_text)

        map_chain = map_prompt | llm | StrOutputParser()
        partial_summaries = map_chain.batch(
            [{"text": p} for p in parts],
            config={"max_concurrency": 3},
        )

        combined = "\n\n".join(
            f"Part {i + 1} summary:\n{s}" for i, s in enumerate(partial_summaries)
        )
        return (final_prompt | structured_llm).invoke({"text": combined})
    except SummarizerError:
        raise
    except Exception as e:
        raise SummarizerError(f"Summarization failed: {e}") from e
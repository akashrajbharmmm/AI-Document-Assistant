from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200


def split_documents(docs: list[Document]) -> list[Document]:
    """Pages ko chhote chunks mein todta hai. Metadata (source, page) chunks mein copy ho jata hai."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = splitter.split_documents(docs)

    # Har chunk ko ek id do, baad mein source snippets dikhane mein kaam aayega
    for i, chunk in enumerate(chunks):
        chunk.metadata["chunk_id"] = i
    return chunks
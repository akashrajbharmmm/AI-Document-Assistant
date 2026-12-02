from pathlib import Path
from langchain_core.documents import Document
from langchain_community.document_loaders import PyPDFLoader, TextLoader

SUPPORTED_EXTENSIONS = {".pdf", ".txt"}


class DocumentLoadError(Exception):
    """Document load na ho paye to ye error raise hoga (API layer ise user-friendly message banayegi)."""


def _remove_empty_pages(docs: list[Document]) -> list[Document]:
    return [d for d in docs if d.page_content and d.page_content.strip()]


def load_pdf(file_path: str | Path) -> list[Document]:
    file_path = Path(file_path)
    try:
        docs = PyPDFLoader(str(file_path)).load()
    except Exception as e:
        raise DocumentLoadError(f"Invalid or corrupted PDF: {e}") from e

    docs = _remove_empty_pages(docs)
    if not docs:
        raise DocumentLoadError(
            "No text found in PDF. It may be a scanned/image-only PDF."
        )

    for d in docs:
        d.metadata["page"] = d.metadata.get("page", 0) + 1  # 0-based -> 1-based
        d.metadata["source"] = file_path.name
    return docs


def load_txt(file_path: str | Path) -> list[Document]:
    file_path = Path(file_path)
    try:
        docs = TextLoader(str(file_path), encoding="utf-8").load()
    except UnicodeDecodeError:
        try:
            docs = TextLoader(str(file_path), encoding="latin-1").load()
        except Exception as e:
            raise DocumentLoadError(f"Could not read text file: {e}") from e
    except Exception as e:
        raise DocumentLoadError(f"Could not read text file: {e}") from e

    docs = _remove_empty_pages(docs)
    if not docs:
        raise DocumentLoadError("The text file is empty.")

    for d in docs:
        d.metadata["page"] = 1
        d.metadata["source"] = file_path.name
    return docs


def load_text(text: str, name: str = "pasted_text") -> list[Document]:
    """User ne text paste kiya ho to seedha Document bana do."""
    if not text or not text.strip():
        raise DocumentLoadError("The pasted text is empty.")
    return [Document(page_content=text.strip(), metadata={"source": name, "page": 1})]


def load_document(file_path: str | Path) -> list[Document]:
    """Extension dekh kar sahi loader chalata hai."""
    file_path = Path(file_path)
    if not file_path.exists():
        raise DocumentLoadError(f"File not found: {file_path}")

    ext = file_path.suffix.lower()
    if ext == ".pdf":
        return load_pdf(file_path)
    if ext == ".txt":
        return load_txt(file_path)
    raise DocumentLoadError(
        f"Unsupported file type '{ext}'. Only PDF and TXT are allowed."
    )


def get_document_info(docs: list[Document]) -> dict:
    """Sidebar mein dikhane ke liye basic info."""
    full_text = "\n".join(d.page_content for d in docs)
    return {
        "name": docs[0].metadata.get("source", "unknown"),
        "pages": len(docs),
        "characters": len(full_text),
        "words": len(full_text.split()),
    }
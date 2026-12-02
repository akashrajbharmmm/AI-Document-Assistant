import sys
from app.services.document_loader import (
    load_document, load_text, get_document_info, DocumentLoadError,
)

path = sys.argv[1] if len(sys.argv) > 1 else None

try:
    if path:
        docs = load_document(path)
    else:
        docs = load_text("Machine Learning is a branch of AI. " * 20)

    print("INFO:", get_document_info(docs))
    print("\nFirst doc metadata:", docs[0].metadata)
    print("\nFirst 300 chars:\n", docs[0].page_content[:300])
except DocumentLoadError as e:
    print("LOAD ERROR:", e)
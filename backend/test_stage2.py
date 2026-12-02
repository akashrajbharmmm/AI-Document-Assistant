import sys
from app.services.document_loader import load_document, DocumentLoadError
from app.services.text_splitter import split_documents
from app.services.vector_store import create_vector_store, load_vector_store, VectorStoreError

path = sys.argv[1]
doc_id = "test_doc"

try:
    docs = load_document(path)
    chunks = split_documents(docs)
    print(f"Pages: {len(docs)} -> Chunks: {len(chunks)}")
    print("Chunk 0 preview:\n", chunks[0].page_content[:200], "\n")

    create_vector_store(chunks, doc_id)
    print("FAISS index created and saved.")

    store = load_vector_store(doc_id)
    query = input("Search query likho (e.g. education, skills, projects): ")
    results = store.similarity_search(query, k=3)

    for i, r in enumerate(results, 1):
        print(f"\n--- Result {i} | page {r.metadata['page']} | chunk {r.metadata['chunk_id']} ---")
        print(r.page_content[:300])
except (DocumentLoadError, VectorStoreError) as e:
    print("ERROR:", e)
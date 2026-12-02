from app.services.rag import answer_question, RAGError
from app.services.vector_store import VectorStoreError

DOC_ID = "test_doc"  # Stage 2 mein jo index bana tha

print("Document se sawal pucho (band karne ke liye 'exit' likho)")
while True:
    q = input("\nTum: ").strip()
    if q.lower() in {"exit", "quit"}:
        break
    try:
        result = answer_question(DOC_ID, q)
        print("\nAI:", result["answer"])
        print("\nSources:")
        for s in result["sources"]:
            print(f"  - {s['source']} | page {s['page']} | chunk {s['chunk_id']}")
    except (RAGError, VectorStoreError) as e:
        print("ERROR:", e)
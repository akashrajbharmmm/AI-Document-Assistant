from app.services.chat import chat_with_document, clear_history
from app.services.rag import RAGError
from app.services.vector_store import VectorStoreError

DOC_ID = "test_doc"
SESSION_ID = "test_session"

print("Chat shuru. 'clear' = history saaf, 'exit' = band")
while True:
    q = input("\nTum: ").strip()
    if q.lower() in {"exit", "quit"}:
        break
    if q.lower() == "clear":
        clear_history(SESSION_ID)
        print("History clear ho gayi.")
        continue
    try:
        result = chat_with_document(DOC_ID, SESSION_ID, q)
        print(f"\n[Standalone question]: {result['standalone_question']}")
        print("\nAI:", result["answer"])
        if result["sources"]:
            print("\nSources:")
            for s in result["sources"]:
                print(f"  - {s['source']} | page {s['page']} | chunk {s['chunk_id']}")
    except (RAGError, VectorStoreError) as e:
        print("ERROR:", e)
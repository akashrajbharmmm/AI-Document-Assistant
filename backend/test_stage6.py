from app.services.chat import chat_with_document, clear_history
from app.services.explainer import explain_answer, ExplainError
from app.services.rag import RAGError
from app.services.vector_store import VectorStoreError

DOC_ID = "test_doc"
SESSION_ID = "explain_test"

question = input("Document se sawal pucho: ").strip()
level = input("Level (beginner / intermediate / technical): ").strip().lower() or "beginner"

try:
    chat = chat_with_document(DOC_ID, SESSION_ID, question)
    print("\nAI ANSWER:\n", chat["answer"])

    exp = explain_answer(DOC_ID, question, chat["answer"], level)

    print(f"\n=== EXPLANATION ({level}) ===\n", exp.simple_explanation)
    print("\nREAL-WORLD EXAMPLE:\n", exp.real_world_example)
    print("\nDIFFICULT TERMS:")
    for t in exp.difficult_terms:
        print(f"  - {t.term}: {t.meaning}")
    print("\nSTEP BY STEP:")
    for i, s in enumerate(exp.step_by_step, 1):
        print(f"  {i}. {s}")
except (RAGError, VectorStoreError, ExplainError) as e:
    print("ERROR:", e)
finally:
    clear_history(SESSION_ID)
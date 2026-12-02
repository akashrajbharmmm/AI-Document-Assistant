import sys
from app.services.document_loader import load_document, DocumentLoadError
from app.services.summarizer import summarize_document, SummarizerError

path = sys.argv[1]

try:
    docs = load_document(path)
    summary = summarize_document(docs)

    print("OVERVIEW:\n", summary.overview)
    print("\nIMPORTANT POINTS:")
    for p in summary.important_points:
        print("  -", p)
    print("\nKEY TAKEAWAYS:")
    for t in summary.key_takeaways:
        print("  -", t)
    print("\nDEFINITIONS:")
    for d in summary.definitions:
        print(f"  - {d.term}: {d.meaning}")
    print("\nSECTIONS:")
    for s in summary.sections:
        print(f"  - {s.title}: {s.summary}")
except (DocumentLoadError, SummarizerError) as e:
    print("ERROR:", e)
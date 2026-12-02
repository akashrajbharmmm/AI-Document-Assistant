import json
import shutil
from datetime import datetime, timezone

from app.config import BASE_DIR, UPLOAD_DIR, VECTORSTORE_DIR

REGISTRY_PATH = BASE_DIR / "data" / "registry.json"


def _read() -> dict:
    if not REGISTRY_PATH.exists():
        return {}
    try:
        return json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def _write(data: dict) -> None:
    REGISTRY_PATH.parent.mkdir(parents=True, exist_ok=True)
    REGISTRY_PATH.write_text(json.dumps(data, indent=2), encoding="utf-8")


def add_document(doc_id: str, info: dict) -> dict:
    data = _read()
    record = {
        "doc_id": doc_id,
        **info,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "summary": None,
    }
    data[doc_id] = record
    _write(data)
    return record


def list_documents() -> list[dict]:
    docs = list(_read().values())
    return sorted(docs, key=lambda d: d["created_at"], reverse=True)


def get_document(doc_id: str) -> dict | None:
    return _read().get(doc_id)


def save_summary(doc_id: str, summary: dict) -> None:
    data = _read()
    if doc_id in data:
        data[doc_id]["summary"] = summary
        _write(data)


def delete_document(doc_id: str) -> bool:
    data = _read()
    if doc_id not in data:
        return False
    del data[doc_id]
    _write(data)

    shutil.rmtree(VECTORSTORE_DIR / doc_id, ignore_errors=True)
    for f in UPLOAD_DIR.glob(f"{doc_id}.*"):
        f.unlink(missing_ok=True)
    return True
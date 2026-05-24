from __future__ import annotations
import json
import os
import sqlite3
import uuid
from datetime import datetime, timezone
from typing import Any, Optional

DB_PATH = os.environ.get("DB_PATH", "extractions.db")


def _conn() -> sqlite3.Connection:
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c


def init() -> None:
    with _conn() as c:
        c.execute(
            """
            CREATE TABLE IF NOT EXISTS extractions (
                id TEXT PRIMARY KEY,
                filename TEXT NOT NULL,
                doc_type TEXT NOT NULL,
                created_at TEXT NOT NULL,
                data_json TEXT NOT NULL,
                source_text TEXT
            )
            """
        )


def save(filename: str, doc_type: str, data: dict[str, Any], source_text: str) -> dict[str, Any]:
    rec = {
        "id": uuid.uuid4().hex,
        "filename": filename,
        "doc_type": doc_type,
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "data": data,
    }
    with _conn() as c:
        c.execute(
            "INSERT INTO extractions (id, filename, doc_type, created_at, data_json, source_text) VALUES (?,?,?,?,?,?)",
            (rec["id"], rec["filename"], rec["doc_type"], rec["created_at"], json.dumps(data), source_text),
        )
    return rec


def list_all() -> list[dict[str, Any]]:
    with _conn() as c:
        rows = c.execute(
            "SELECT id, filename, doc_type, created_at FROM extractions ORDER BY created_at DESC"
        ).fetchall()
    return [dict(r) for r in rows]


def get(extraction_id: str) -> Optional[dict[str, Any]]:
    with _conn() as c:
        row = c.execute(
            "SELECT id, filename, doc_type, created_at, data_json FROM extractions WHERE id = ?",
            (extraction_id,),
        ).fetchone()
    if not row:
        return None
    d = dict(row)
    d["data"] = json.loads(d.pop("data_json"))
    return d

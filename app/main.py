from __future__ import annotations
import os
from typing import Literal

from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ValidationError

from . import db
from .extractor import extract, extract_text
from .schemas import SCHEMA_MAP

load_dotenv()
db.init()

app = FastAPI(title="IntellifyAI Document Extraction Engine")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

ALLOWED_EXT = (".pdf", ".txt", ".md")


@app.get("/health")
def health():
    return {"ok": True, "model": os.environ.get("NVIDIA_MODEL", "meta/llama-3.3-70b-instruct")}


@app.get("/doc-types")
def doc_types():
    return {"types": list(SCHEMA_MAP.keys())}


@app.post("/extract")
async def extract_endpoint(
    file: UploadFile = File(...),
    doc_type: Literal["invoice", "resume"] = Form(...),
):
    name = (file.filename or "").lower()
    if not name.endswith(ALLOWED_EXT):
        raise HTTPException(415, f"Unsupported file type. Allowed: {ALLOWED_EXT}")

    raw = await file.read()
    if not raw:
        raise HTTPException(400, "Empty file")

    try:
        source_text = extract_text(file.filename, raw)
    except Exception as e:
        raise HTTPException(422, f"Text extraction failed: {e}")

    try:
        data = extract(doc_type, file.filename, raw)
    except ValidationError as e:
        raise HTTPException(422, f"Schema validation failed: {e.errors()}")
    except RuntimeError as e:
        raise HTTPException(500, str(e))
    except Exception as e:
        raise HTTPException(500, f"Extraction failed: {e}")

    rec = db.save(file.filename, doc_type, data, source_text)
    return rec


@app.get("/extractions")
def extractions_list():
    return {"items": db.list_all()}


@app.get("/extractions/{extraction_id}")
def extraction_get(extraction_id: str):
    rec = db.get(extraction_id)
    if not rec:
        raise HTTPException(404, "Not found")
    return rec

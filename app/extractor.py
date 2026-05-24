from __future__ import annotations
import io
import json
import os
import re
from typing import Any

import pdfplumber
from openai import OpenAI
from pydantic import ValidationError

from .schemas import schema_for, schema_json_example


def extract_text(filename: str, data: bytes) -> str:
    name = filename.lower()
    if name.endswith(".pdf"):
        with pdfplumber.open(io.BytesIO(data)) as pdf:
            pages = [p.extract_text() or "" for p in pdf.pages]
        return "\n\n".join(pages).strip()
    if name.endswith(".txt") or name.endswith(".md"):
        return data.decode("utf-8", errors="replace").strip()
    raise ValueError(f"Unsupported file type: {filename}")


def _client() -> OpenAI:
    api_key = os.environ.get("NVIDIA_API_KEY")
    if not api_key:
        raise RuntimeError("NVIDIA_API_KEY is not set")
    base_url = os.environ.get("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1")
    return OpenAI(api_key=api_key, base_url=base_url)


def _model() -> str:
    return os.environ.get("NVIDIA_MODEL", "meta/llama-3.3-70b-instruct")


SYSTEM_PROMPT = """You are a strict document data extractor.

Rules:
- Output ONLY valid JSON matching the schema example shape exactly. No prose, no markdown fences.
- Every leaf field is an object: {"value": <typed value or null>, "confidence": "high"|"medium"|"low", "note": <string or null>}.
- "high" = value appears literally and unambiguously in the source.
- "medium" = value is inferable but formatting was normalized or context was needed.
- "low" = value is uncertain or guessed; prefer null + note over guessing.
- If a field is NOT present in the source, set value to null and confidence to "low" with a short note. NEVER invent values.
- Numbers must be numeric (not strings). Dates as ISO 8601 (YYYY-MM-DD) when possible.
- Lists (line_items, experience, education, skills) should be empty arrays if absent."""


def _build_user_prompt(doc_type: str, text: str) -> str:
    example = schema_json_example(doc_type)
    return (
        f"Document type: {doc_type}\n\n"
        f"Output JSON shape (this is the exact structure to follow):\n{example}\n\n"
        f"--- BEGIN SOURCE DOCUMENT ---\n{text}\n--- END SOURCE DOCUMENT ---\n\n"
        f"Return only the JSON object."
    )


_JSON_RE = re.compile(r"\{.*\}", re.S)


def _parse_json(raw: str) -> dict[str, Any]:
    raw = raw.strip()
    if raw.startswith("```"):
        raw = re.sub(r"^```(?:json)?", "", raw).strip()
        raw = re.sub(r"```$", "", raw).strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        m = _JSON_RE.search(raw)
        if not m:
            raise
        return json.loads(m.group(0))


def call_llm(doc_type: str, text: str) -> tuple[dict[str, Any], str]:
    client = _client()
    resp = client.chat.completions.create(
        model=_model(),
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": _build_user_prompt(doc_type, text)},
        ],
        temperature=0.1,
        max_tokens=2048,
        response_format={"type": "json_object"},
    )
    raw = resp.choices[0].message.content or ""
    return _parse_json(raw), raw


def extract(doc_type: str, filename: str, data: bytes) -> dict[str, Any]:
    """Full pipeline: bytes -> text -> LLM -> validated dict."""
    Schema = schema_for(doc_type)
    text = extract_text(filename, data)
    if not text:
        raise ValueError("No text could be extracted from the file.")

    parsed, raw = call_llm(doc_type, text)
    try:
        validated = Schema.model_validate(parsed)
    except ValidationError as e:
        # one retry with explicit error feedback
        client = _client()
        repair_prompt = (
            "Your previous output failed schema validation with these errors:\n"
            f"{e.errors()}\n\n"
            "Return a corrected JSON object matching the required shape. "
            "Output JSON only."
        )
        resp = client.chat.completions.create(
            model=_model(),
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": _build_user_prompt(doc_type, text)},
                {"role": "assistant", "content": raw},
                {"role": "user", "content": repair_prompt},
            ],
            temperature=0.0,
            max_tokens=2048,
            response_format={"type": "json_object"},
        )
        raw2 = resp.choices[0].message.content or ""
        parsed = _parse_json(raw2)
        validated = Schema.model_validate(parsed)

    return validated.model_dump()

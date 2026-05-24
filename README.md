# Document Extraction Engine

Upload a PDF or text document, get back validated structured JSON with per-field confidence — for **invoices** and **resumes**. Built for the IntellifyAI skill assessment (Track A).

## Stack
- **Backend**: FastAPI + Pydantic v2
- **PDF parsing**: `pdfplumber`
- **LLM**: NVIDIA NIM (OpenAI-compatible API), default model `meta/llama-3.3-70b-instruct`
- **Storage**: SQLite
- **UI**: Streamlit

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows
pip install -r requirements.txt
copy .env.example .env             # then put your NVIDIA_API_KEY in it
```

Get an NVIDIA API key at https://build.nvidia.com (free tier available).

## Run

Two processes — backend on :8000, UI on :8501.

```bash
# terminal 1
uvicorn app.main:app --reload --port 8000

# terminal 2
streamlit run ui.py
```

Open http://localhost:8501.

## API

| Method | Path | Description |
|---|---|---|
| POST | `/extract` | multipart: `file`, `doc_type` (`invoice`\|`resume`) → record |
| GET | `/extractions` | list past extractions |
| GET | `/extractions/{id}` | full extraction record |
| GET | `/doc-types` | supported types |
| GET | `/health` | sanity check |

Quick curl:
```bash
curl -F "file=@invoice.pdf" -F "doc_type=invoice" http://localhost:8000/extract
```

## How extraction works

1. **Text extraction**: `pdfplumber` for PDFs, raw decode for `.txt`/`.md`. If no text is recovered, we 422 — we do not hand garbage to the LLM.
2. **LLM call**: a strict system prompt + a JSON skeleton example for the chosen doc type. We use `response_format={"type": "json_object"}` and `temperature=0.1` for determinism.
3. **Parse & validate**: response is parsed (with markdown fence stripping as a safety net) and validated against the Pydantic schema for the doc type.
4. **One retry on validation failure**: if Pydantic rejects the output, we send the validation errors back to the model and ask it to repair the JSON. After that, we surface a 422.

### Confidence model
Every leaf field is `{value, confidence: high|medium|low, note}`.
- `high` — value appears literally and unambiguously in the source
- `medium` — value was inferred / normalized (e.g. date formatted to ISO)
- `low` — uncertain or missing; we instruct the model to prefer `null` + a note over guessing

The prompt explicitly forbids inventing values. Required fields that aren't in the source come back as `null` with `confidence: "low"` and a short explanation in `note` — never hallucinated.

### Schemas

**Invoice** — `vendor`, `invoice_number`, `date`, `due_date`, `bill_to`, `line_items[]` (description, quantity, unit_price, total), `subtotal`, `tax`, `total`, `currency`

**Resume** — `name`, `email`, `phone`, `location`, `summary`, `skills` (list), `experience[]` (company, role, start, end, description), `education[]` (institution, degree, field_of_study, start, end)

Defined in `app/schemas.py`.

## How extraction failures are handled
- Unsupported file extension → **415**
- Empty file → **400**
- PDF text extraction crash or no text recovered → **422 "Text extraction failed"**
- LLM JSON unparseable after retry → **500**
- Pydantic schema mismatch after one repair attempt → **422 "Schema validation failed"** with the validation errors

## Limitations & how I'd improve accuracy

- **Scanned PDFs / image-only PDFs** — `pdfplumber` returns empty text. Fix: route to OCR (Tesseract or a vision LLM like `meta/llama-3.2-90b-vision-instruct` on NVIDIA NIM) when the recovered text is below a threshold.
- **Complex multi-column layouts** — pdfplumber can interleave columns. Fix: use `pdfplumber`'s table extraction for known invoice templates, or switch to a layout-aware parser (Unstructured, Docling) for problem documents.
- **Confidence is self-reported by the LLM** — better signal would come from cross-checking values against the source (e.g. regex/literal lookup) and downgrading confidence when the value isn't a substring of the document.
- **Long documents** — currently we send the whole text. For multi-page documents we'd chunk + summarize or do field-targeted retrieval.
- **No human-in-the-loop correction** — listed as a bonus; the schema already supports it via the `data_json` column.

## Project layout
```
app/
  main.py        FastAPI app and endpoints
  schemas.py     Pydantic schemas + JSON skeleton examples
  extractor.py   PDF/text → LLM → validated dict
  db.py          SQLite persistence
ui.py            Streamlit frontend
requirements.txt
.env.example
```

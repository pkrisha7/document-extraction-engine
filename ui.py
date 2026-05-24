from __future__ import annotations
import os
import requests
import streamlit as st

API = os.environ.get("API_URL", "http://localhost:8000")

st.set_page_config(page_title="Document Extraction Engine", layout="wide")
st.title("Document Extraction Engine")

CONF_COLORS = {"high": "#16a34a", "medium": "#ca8a04", "low": "#dc2626"}


def badge(conf: str) -> str:
    color = CONF_COLORS.get(conf, "#6b7280")
    return (
        f"<span style='background:{color};color:white;padding:2px 8px;"
        f"border-radius:10px;font-size:0.75rem;font-weight:600;"
        f"text-transform:uppercase;'>{conf}</span>"
    )


def render_field(label: str, field: dict | None):
    if not isinstance(field, dict):
        st.write(f"**{label}**: {field}")
        return
    val = field.get("value")
    conf = field.get("confidence", "low")
    note = field.get("note")
    display = "_(missing)_" if val in (None, "", []) else val
    st.markdown(
        f"**{label}** &nbsp; {badge(conf)}<br/>{display}"
        + (f"<br/><small style='color:#6b7280'>{note}</small>" if note else ""),
        unsafe_allow_html=True,
    )


def render_invoice(data: dict):
    cols = st.columns(2)
    pairs = [
        ("Vendor", "vendor"), ("Invoice #", "invoice_number"),
        ("Date", "date"), ("Due date", "due_date"),
        ("Bill to", "bill_to"), ("Currency", "currency"),
        ("Subtotal", "subtotal"), ("Tax", "tax"),
        ("Total", "total"),
    ]
    for i, (label, key) in enumerate(pairs):
        with cols[i % 2]:
            render_field(label, data.get(key))
    st.divider()
    st.subheader("Line items")
    items = data.get("line_items") or []
    if not items:
        st.caption("No line items extracted.")
    for idx, item in enumerate(items, 1):
        with st.expander(f"Item {idx}", expanded=True):
            c1, c2, c3, c4 = st.columns(4)
            with c1: render_field("Description", item.get("description"))
            with c2: render_field("Qty", item.get("quantity"))
            with c3: render_field("Unit price", item.get("unit_price"))
            with c4: render_field("Total", item.get("total"))


def render_resume(data: dict):
    cols = st.columns(2)
    pairs = [("Name", "name"), ("Email", "email"), ("Phone", "phone"), ("Location", "location")]
    for i, (label, key) in enumerate(pairs):
        with cols[i % 2]:
            render_field(label, data.get(key))
    render_field("Summary", data.get("summary"))
    render_field("Skills", data.get("skills"))
    st.divider()
    st.subheader("Experience")
    for exp in data.get("experience") or []:
        with st.expander(
            f"{(exp.get('role') or {}).get('value') or '—'} @ {(exp.get('company') or {}).get('value') or '—'}",
            expanded=True,
        ):
            c1, c2, c3 = st.columns(3)
            with c1: render_field("Company", exp.get("company"))
            with c2: render_field("Role", exp.get("role"))
            with c3: render_field("Dates", {
                "value": f"{(exp.get('start') or {}).get('value')} – {(exp.get('end') or {}).get('value')}",
                "confidence": (exp.get("start") or {}).get("confidence", "low"),
            })
            render_field("Description", exp.get("description"))
    st.subheader("Education")
    for edu in data.get("education") or []:
        with st.expander(
            f"{(edu.get('degree') or {}).get('value') or '—'} — {(edu.get('institution') or {}).get('value') or '—'}",
            expanded=True,
        ):
            c1, c2, c3 = st.columns(3)
            with c1: render_field("Institution", edu.get("institution"))
            with c2: render_field("Degree", edu.get("degree"))
            with c3: render_field("Field", edu.get("field_of_study"))


RENDERERS = {"invoice": render_invoice, "resume": render_resume}


tab_extract, tab_history = st.tabs(["Extract", "History"])

with tab_extract:
    col_l, col_r = st.columns([1, 2])
    with col_l:
        doc_type = st.selectbox("Document type", ["invoice", "resume"])
        uploaded = st.file_uploader("Upload PDF or TXT", type=["pdf", "txt", "md"])
        go = st.button("Extract", type="primary", disabled=not uploaded)
    with col_r:
        if go and uploaded:
            with st.spinner("Extracting…"):
                try:
                    r = requests.post(
                        f"{API}/extract",
                        files={"file": (uploaded.name, uploaded.getvalue())},
                        data={"doc_type": doc_type},
                        timeout=180,
                    )
                except requests.RequestException as e:
                    st.error(f"Request failed: {e}")
                    r = None
            if r is not None:
                if r.status_code != 200:
                    st.error(f"{r.status_code}: {r.text}")
                else:
                    rec = r.json()
                    st.success(f"Extracted ({rec['id'][:8]})")
                    RENDERERS[rec["doc_type"]](rec["data"])
                    with st.expander("Raw JSON"):
                        st.json(rec["data"])

with tab_history:
    try:
        items = requests.get(f"{API}/extractions", timeout=10).json().get("items", [])
    except Exception as e:
        st.error(f"Could not load history: {e}")
        items = []
    if not items:
        st.caption("No extractions yet.")
    for it in items:
        with st.expander(f"{it['filename']}  ·  {it['doc_type']}  ·  {it['created_at']}"):
            try:
                full = requests.get(f"{API}/extractions/{it['id']}", timeout=10).json()
                RENDERERS[full["doc_type"]](full["data"])
            except Exception as e:
                st.error(str(e))

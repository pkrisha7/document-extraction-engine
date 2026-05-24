"""Generate realistic sample PDFs for testing the extraction engine.

Usage:
    pip install reportlab
    python samples/generate_samples.py
"""
from __future__ import annotations
import os
from reportlab.lib.pagesizes import LETTER
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak,
)

OUT = os.path.dirname(__file__)


# ---------------- Invoice ----------------

def build_invoice(path: str):
    doc = SimpleDocTemplate(path, pagesize=LETTER,
                            leftMargin=0.6 * inch, rightMargin=0.6 * inch,
                            topMargin=0.6 * inch, bottomMargin=0.6 * inch)
    styles = getSampleStyleSheet()
    h1 = ParagraphStyle("h1", parent=styles["Heading1"], fontSize=22, textColor=colors.HexColor("#0f172a"))
    small = ParagraphStyle("small", parent=styles["Normal"], fontSize=9, textColor=colors.HexColor("#475569"))
    label = ParagraphStyle("label", parent=styles["Normal"], fontSize=8, textColor=colors.HexColor("#64748b"), spaceAfter=2)
    val = ParagraphStyle("val", parent=styles["Normal"], fontSize=10, textColor=colors.HexColor("#0f172a"))

    elements = []

    header = Table([
        [Paragraph("<b>NorthBridge Supplies Ltd.</b>", h1),
         Paragraph("<b>INVOICE</b>", h1)],
        [Paragraph("221B Industrial Way<br/>Sheffield, S1 4DP<br/>United Kingdom<br/>VAT: GB 412 990 776", small),
         Paragraph("Invoice #: <b>NB-2025-00834</b><br/>"
                   "Issue date: <b>2025-03-12</b><br/>"
                   "Due date: <b>2025-04-11</b><br/>"
                   "Currency: <b>GBP</b>", small)],
    ], colWidths=[3.5 * inch, 3.5 * inch])
    header.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ALIGN", (1, 0), (1, -1), "RIGHT"),
    ]))
    elements.append(header)
    elements.append(Spacer(1, 0.25 * inch))

    parties = Table([
        [Paragraph("BILL TO", label), Paragraph("SHIP TO", label)],
        [Paragraph("Helix Robotics Inc.<br/>Attn: Accounts Payable<br/>"
                   "1450 Innovation Park, Cambridge CB4 0WS<br/>United Kingdom", val),
         Paragraph("Helix Robotics — Warehouse 3<br/>"
                   "Unit 12, Cambridge CB4 0WX<br/>United Kingdom", val)],
    ], colWidths=[3.5 * inch, 3.5 * inch])
    parties.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f1f5f9")),
        ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    elements.append(parties)
    elements.append(Spacer(1, 0.3 * inch))

    line_rows = [
        ["#", "Description", "Qty", "Unit price", "Total"],
        ["1", "Precision linear actuator, 200mm stroke (model LA-200X)", "8", "£142.50", "£1,140.00"],
        ["2", "Servo motor driver board, dual-channel", "12", "£87.20", "£1,046.40"],
        ["3", "Industrial M12 sensor cable, 5m, IP67", "40", "£11.75", "£470.00"],
        ["4", "Custom CNC bracket, anodised aluminium (part HRX-441)", "6", "£64.00", "£384.00"],
        ["5", "On-site calibration service (per engineer-hour)", "4", "£95.00", "£380.00"],
    ]
    items = Table(line_rows, colWidths=[0.4 * inch, 3.6 * inch, 0.6 * inch, 1.1 * inch, 1.3 * inch])
    items.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f172a")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("ALIGN", (2, 0), (-1, -1), "RIGHT"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
        ("LINEBELOW", (0, 0), (-1, -1), 0.25, colors.HexColor("#e2e8f0")),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    elements.append(items)
    elements.append(Spacer(1, 0.2 * inch))

    totals = Table([
        ["Subtotal", "£3,420.40"],
        ["VAT (20%)", "£684.08"],
        ["Shipping", "£35.00"],
        ["Total due", "£4,139.48"],
    ], colWidths=[5.7 * inch, 1.3 * inch], hAlign="RIGHT")
    totals.setStyle(TableStyle([
        ("ALIGN", (0, 0), (-1, -1), "RIGHT"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("LINEABOVE", (0, -1), (-1, -1), 1, colors.HexColor("#0f172a")),
        ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    elements.append(totals)
    elements.append(Spacer(1, 0.4 * inch))

    elements.append(Paragraph(
        "<b>Payment details</b><br/>"
        "Bank: Barclays UK &nbsp;&nbsp; Sort code: 20-71-64 &nbsp;&nbsp; Account: 50937821<br/>"
        "Reference: NB-2025-00834 &nbsp;&nbsp; Terms: Net 30 days from invoice date.<br/>"
        "Late payments incur 4% interest per month under the Late Payment of Commercial Debts Act 1998.",
        small,
    ))
    elements.append(Spacer(1, 0.2 * inch))
    elements.append(Paragraph(
        "Questions? accounts@northbridge-supplies.co.uk &nbsp;·&nbsp; +44 114 555 0182",
        small,
    ))

    doc.build(elements)


# ---------------- Resume ----------------

def build_resume(path: str):
    doc = SimpleDocTemplate(path, pagesize=LETTER,
                            leftMargin=0.7 * inch, rightMargin=0.7 * inch,
                            topMargin=0.6 * inch, bottomMargin=0.6 * inch)
    styles = getSampleStyleSheet()
    name = ParagraphStyle("name", parent=styles["Heading1"], fontSize=24,
                          textColor=colors.HexColor("#0f172a"), spaceAfter=2)
    contact = ParagraphStyle("contact", parent=styles["Normal"], fontSize=9,
                             textColor=colors.HexColor("#475569"), spaceAfter=10)
    section = ParagraphStyle("section", parent=styles["Heading2"], fontSize=12,
                             textColor=colors.HexColor("#0f172a"),
                             spaceBefore=10, spaceAfter=6,
                             borderPadding=(0, 0, 2, 0),
                             borderColor=colors.HexColor("#cbd5e1"),
                             borderWidth=0, leading=14)
    body = ParagraphStyle("body", parent=styles["Normal"], fontSize=10,
                          textColor=colors.HexColor("#1e293b"), leading=14)
    role = ParagraphStyle("role", parent=styles["Normal"], fontSize=10.5,
                          textColor=colors.HexColor("#0f172a"), leading=14)

    e = []
    e.append(Paragraph("Priya Raman", name))
    e.append(Paragraph(
        "Senior Software Engineer &nbsp;·&nbsp; Berlin, Germany &nbsp;·&nbsp; "
        "priya.raman@protonmail.com &nbsp;·&nbsp; +49 151 2233 4477 &nbsp;·&nbsp; "
        "github.com/praman &nbsp;·&nbsp; linkedin.com/in/priya-raman",
        contact,
    ))

    e.append(Paragraph("SUMMARY", section))
    e.append(Paragraph(
        "Backend engineer with 8 years of experience designing distributed data systems, "
        "low-latency APIs and ML inference pipelines. Strong Python and Go background, "
        "comfortable across the stack from PostgreSQL internals to Kubernetes operators. "
        "Previously led a 6-person platform team at a Series C fintech.",
        body,
    ))

    e.append(Paragraph("SKILLS", section))
    e.append(Paragraph(
        "<b>Languages:</b> Python, Go, TypeScript, SQL, Rust (working knowledge)<br/>"
        "<b>Infrastructure:</b> Kubernetes, Terraform, AWS (EKS, RDS, Kinesis), GCP, Docker<br/>"
        "<b>Data:</b> PostgreSQL, Redis, Kafka, ClickHouse, Snowflake, dbt<br/>"
        "<b>ML / AI:</b> PyTorch, Hugging Face Transformers, LangChain, vLLM, vector databases",
        body,
    ))

    e.append(Paragraph("EXPERIENCE", section))

    def exp(rng, role_str, desc):
        e.append(Paragraph(role_str, role))
        e.append(Paragraph(rng, contact))
        e.append(Paragraph(desc, body))
        e.append(Spacer(1, 0.06 * inch))

    exp(
        "Jun 2022 – Present",
        "<b>Staff Engineer</b> — Klarbo GmbH (fintech, Berlin)",
        "Lead engineer on the real-time risk scoring platform processing 12k transactions/sec. "
        "Migrated the scoring pipeline from a monolithic Python service to a Go + Kafka streaming "
        "architecture, cutting p99 latency from 480ms to 70ms. Mentor 4 mid-level engineers and run "
        "the weekly architecture review.",
    )
    exp(
        "Aug 2019 – May 2022",
        "<b>Senior Backend Engineer</b> — Helix Robotics (Cambridge, UK)",
        "Built the telemetry ingestion service for an industrial robotics fleet (8,000+ devices). "
        "Designed the ClickHouse schema and rollup pipeline; introduced contract tests across 14 "
        "internal services. Owned on-call rotation for the data platform.",
    )
    exp(
        "Sep 2017 – Jul 2019",
        "<b>Software Engineer</b> — Atlas Mapping Co. (Bangalore, India)",
        "Worked on the geocoding pipeline and tile-rendering backend. Reduced map tile generation "
        "cost by 38% through aggressive caching and on-demand rendering.",
    )

    e.append(Paragraph("EDUCATION", section))
    e.append(Paragraph(
        "<b>M.Sc. Computer Science</b> — Technical University of Munich, 2015 – 2017<br/>"
        "Thesis on distributed consensus protocols under adversarial network conditions.",
        body,
    ))
    e.append(Paragraph(
        "<b>B.Tech. Computer Science &amp; Engineering</b> — IIT Madras, 2011 – 2015<br/>"
        "Graduated with distinction; recipient of the Institute Merit Scholarship.",
        body,
    ))

    e.append(Paragraph("LANGUAGES", section))
    e.append(Paragraph("English (native), German (C1), Tamil (native), Hindi (fluent)", body))

    doc.build(e)


if __name__ == "__main__":
    inv = os.path.join(OUT, "sample_invoice.pdf")
    res = os.path.join(OUT, "sample_resume.pdf")
    build_invoice(inv)
    build_resume(res)
    print(f"Wrote:\n  {inv}\n  {res}")

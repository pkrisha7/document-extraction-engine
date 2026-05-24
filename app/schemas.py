from __future__ import annotations
from typing import Literal, Optional, List, Any, Union
from pydantic import BaseModel, Field

Confidence = Literal["high", "medium", "low"]


class Field_(BaseModel):
    value: Optional[Any] = None
    confidence: Confidence = "low"
    note: Optional[str] = None


class LineItem(BaseModel):
    description: Field_ = Field(default_factory=Field_)
    quantity: Field_ = Field(default_factory=Field_)
    unit_price: Field_ = Field(default_factory=Field_)
    total: Field_ = Field(default_factory=Field_)


class Invoice(BaseModel):
    vendor: Field_
    invoice_number: Field_
    date: Field_
    due_date: Field_
    bill_to: Field_
    line_items: List[LineItem] = []
    subtotal: Field_
    tax: Field_
    total: Field_
    currency: Field_


class ExperienceItem(BaseModel):
    company: Field_ = Field(default_factory=Field_)
    role: Field_ = Field(default_factory=Field_)
    start: Field_ = Field(default_factory=Field_)
    end: Field_ = Field(default_factory=Field_)
    description: Field_ = Field(default_factory=Field_)


class EducationItem(BaseModel):
    institution: Field_ = Field(default_factory=Field_)
    degree: Field_ = Field(default_factory=Field_)
    field_of_study: Field_ = Field(default_factory=Field_)
    start: Field_ = Field(default_factory=Field_)
    end: Field_ = Field(default_factory=Field_)


class Resume(BaseModel):
    name: Field_
    email: Field_
    phone: Field_
    location: Field_
    summary: Field_
    skills: Field_  # value: list[str]
    experience: List[ExperienceItem] = []
    education: List[EducationItem] = []


SCHEMA_MAP = {"invoice": Invoice, "resume": Resume}


def schema_for(doc_type: str) -> type[BaseModel]:
    key = doc_type.lower().strip()
    if key not in SCHEMA_MAP:
        raise ValueError(f"Unknown document type: {doc_type}")
    return SCHEMA_MAP[key]


def schema_json_example(doc_type: str) -> str:
    """Return a JSON skeleton string showing the expected output shape."""
    key = doc_type.lower().strip()
    if key == "invoice":
        return """{
  "vendor": {"value": "Acme Co", "confidence": "high", "note": null},
  "invoice_number": {"value": "INV-001", "confidence": "high", "note": null},
  "date": {"value": "2024-01-15", "confidence": "high", "note": null},
  "due_date": {"value": null, "confidence": "low", "note": "not found"},
  "bill_to": {"value": "Customer Name", "confidence": "medium", "note": null},
  "line_items": [
    {
      "description": {"value": "Widget", "confidence": "high", "note": null},
      "quantity": {"value": 2, "confidence": "high", "note": null},
      "unit_price": {"value": 10.0, "confidence": "high", "note": null},
      "total": {"value": 20.0, "confidence": "high", "note": null}
    }
  ],
  "subtotal": {"value": 20.0, "confidence": "high", "note": null},
  "tax": {"value": 2.0, "confidence": "medium", "note": null},
  "total": {"value": 22.0, "confidence": "high", "note": null},
  "currency": {"value": "USD", "confidence": "high", "note": null}
}"""
    if key == "resume":
        return """{
  "name": {"value": "Jane Doe", "confidence": "high", "note": null},
  "email": {"value": "jane@example.com", "confidence": "high", "note": null},
  "phone": {"value": "+1-555-0100", "confidence": "high", "note": null},
  "location": {"value": "Berlin, DE", "confidence": "medium", "note": null},
  "summary": {"value": "Senior engineer...", "confidence": "medium", "note": null},
  "skills": {"value": ["Python", "FastAPI"], "confidence": "high", "note": null},
  "experience": [
    {
      "company": {"value": "Acme", "confidence": "high", "note": null},
      "role": {"value": "Engineer", "confidence": "high", "note": null},
      "start": {"value": "2020-01", "confidence": "high", "note": null},
      "end": {"value": "2023-06", "confidence": "high", "note": null},
      "description": {"value": "Built X", "confidence": "medium", "note": null}
    }
  ],
  "education": [
    {
      "institution": {"value": "MIT", "confidence": "high", "note": null},
      "degree": {"value": "BSc", "confidence": "high", "note": null},
      "field_of_study": {"value": "CS", "confidence": "high", "note": null},
      "start": {"value": "2014", "confidence": "medium", "note": null},
      "end": {"value": "2018", "confidence": "high", "note": null}
    }
  ]
}"""
    raise ValueError(doc_type)

"""Response models for the documents API."""

from typing import Literal

from pydantic import BaseModel

from app.pipeline import DocumentClassification, ValidationIssue
from app.schemas import Invoice, Receipt

DocumentStatus = Literal["ready", "needs_review"]


class ValidationResult(BaseModel):
    """Validation outcome; ``ok`` is False when any issue has ``error`` severity."""

    ok: bool
    issues: list[ValidationIssue]


class GLSuggestion(BaseModel):
    """The general-ledger account the pipeline suggested."""

    code: str
    name: str
    reasoning: str


class DocumentAnalysisResponse(BaseModel):
    """Everything the pipeline produced for one uploaded document."""

    filename: str
    content_type: str
    status: DocumentStatus
    classification: DocumentClassification
    document: Invoice | Receipt
    validation: ValidationResult
    gl_suggestion: GLSuggestion
    completed_steps: list[str]

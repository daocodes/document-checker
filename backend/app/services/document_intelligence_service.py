"""Minimal Azure Document Intelligence surface for invoices."""

from pathlib import Path
from typing import Any

from azure.ai.documentintelligence import DocumentIntelligenceClient
from azure.ai.documentintelligence.models import AnalyzeDocumentRequest, AnalyzeResult
from azure.core.credentials import AzureKeyCredential
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.schemas import Invoice, Receipt
from app.services._document_mapping import map_invoice, map_receipt

BACKEND_DIR = Path(__file__).resolve().parents[2]


class DocumentIntelligenceSettings(BaseSettings):
    """Reads AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT and _KEY from backend/.env."""

    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_prefix="AZURE_DOCUMENT_INTELLIGENCE_",
        extra="ignore",
    )

    endpoint: str
    key: str


class DocumentIntelligenceService:
    """Sends invoices to the `prebuilt-invoice` model and describes what comes back."""

    INVOICE_MODEL = "prebuilt-invoice"
    RECEIPT_MODEL = "prebuilt-receipt"
    READ_MODEL = "prebuilt-read"

    def __init__(self, settings: DocumentIntelligenceSettings | None = None) -> None:
        settings = settings or DocumentIntelligenceSettings()
        self._client = DocumentIntelligenceClient(
            endpoint=settings.endpoint,
            credential=AzureKeyCredential(settings.key),
        )

    def analyze_invoice(self, path: Path) -> AnalyzeResult:
        """Run a local PDF/PNG/JPEG through the prebuilt-invoice model."""
        return self._analyze(self.INVOICE_MODEL, path)

    def analyze_receipt(self, path: Path) -> AnalyzeResult:
        """Run a local PDF/PNG/JPEG through the prebuilt-receipt model."""
        return self._analyze(self.RECEIPT_MODEL, path)

    def read_text(self, path: Path) -> str:
        """Extract the plain text of a document with the cheap prebuilt-read model.

        This is the OCR step the pipeline runs before classification, so the
        classifier can decide invoice vs receipt without a full extraction.
        """
        return self._analyze(self.READ_MODEL, path).content or ""

    def extract_invoice(self, path: Path) -> Invoice:
        """Analyze with prebuilt-invoice and map the result into the Invoice schema."""
        result = self.analyze_invoice(path)
        document = (result.documents or [None])[0]
        return map_invoice(document.fields or {} if document else {})

    def extract_receipt(self, path: Path) -> Receipt:
        """Analyze with prebuilt-receipt and map the result into the Receipt schema."""
        result = self.analyze_receipt(path)
        document = (result.documents or [None])[0]
        return map_receipt(document.fields or {} if document else {})

    def _analyze(self, model_id: str, path: Path) -> AnalyzeResult:
        """Upload document bytes to a prebuilt model and wait for the result."""
        poller = self._client.begin_analyze_document(
            model_id,
            AnalyzeDocumentRequest(bytes_source=path.read_bytes()),
        )
        return poller.result()

    def describe(self, result: AnalyzeResult) -> str:
        """Render every extracted field as an indented tree: name, type, confidence, value."""
        lines = [
            f"model: {result.model_id}  api: {result.api_version}  "
            f"pages: {len(result.pages or [])}"
        ]
        for i, document in enumerate(result.documents or [], start=1):
            lines.append(
                f"\n=== document {i}: {document.doc_type} "
                f"(confidence {document.confidence:.2f}) ==="
            )
            for name, field in sorted((document.fields or {}).items()):
                self._describe_field(lines, name, field.as_dict(), indent=0)
        return "\n".join(lines)

    def _describe_field(
        self, lines: list[str], name: str, field: dict[str, Any], indent: int
    ) -> None:
        pad = "  " * indent
        field_type = field.get("type", "?")
        confidence = field.get("confidence")
        conf = f"{confidence:.2f}" if confidence is not None else "  - "

        if "valueObject" in field:
            lines.append(f"{pad}{name} <{field_type}> conf={conf}")
            for child_name, child in field["valueObject"].items():
                self._describe_field(lines, child_name, child, indent + 1)
        elif "valueArray" in field:
            items = field["valueArray"]
            lines.append(f"{pad}{name} <array[{len(items)}]>")
            for i, item in enumerate(items, start=1):
                self._describe_field(lines, f"[{i}]", item, indent + 1)
        else:
            lines.append(f"{pad}{name} <{field_type}> conf={conf}: {self._value(field)!r}")

    @staticmethod
    def _value(field: dict[str, Any]) -> Any:
        """Pick the typed value (valueString, valueCurrency, ...) or fall back to raw text."""
        for key, value in field.items():
            if key.startswith("value"):
                return value
        return field.get("content")

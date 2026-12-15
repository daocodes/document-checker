"""The concrete pipeline steps: read, classify, extract (routing), validate.

Each step is a small callable object that depends only on explicit interfaces
(the Document Intelligence service and the classifier), so the pipeline stays
testable and the Azure SDK never leaks past the service boundary.
"""

from app.pipeline.base import Pipeline, PipelineContext
from app.pipeline.classification import DocumentClassifier
from app.pipeline.validation import validate_financial_document
from app.services.document_intelligence_service import DocumentIntelligenceService


class ReadStep:
    """OCR the file into plain text with the cheap prebuilt-read model."""

    name = "read"

    def __init__(self, di: DocumentIntelligenceService) -> None:
        self._di = di

    def __call__(self, ctx: PipelineContext) -> PipelineContext:
        ctx.text = self._di.read_text(ctx.file_path)
        return ctx


class ClassifyStep:
    """Decide invoice vs receipt from the extracted text."""

    name = "classify"

    def __init__(self, classifier: DocumentClassifier) -> None:
        self._classifier = classifier

    def __call__(self, ctx: PipelineContext) -> PipelineContext:
        if ctx.text is None:
            raise ValueError("ClassifyStep requires ctx.text; run ReadStep first.")
        ctx.classification = self._classifier.classify(ctx.text)
        return ctx


class ExtractStep:
    """Route to the matching Document Intelligence model and map to a schema model."""

    name = "extract"

    def __init__(self, di: DocumentIntelligenceService) -> None:
        self._di = di

    def __call__(self, ctx: PipelineContext) -> PipelineContext:
        if ctx.classification is None:
            raise ValueError("ExtractStep requires ctx.classification; run ClassifyStep first.")
        if ctx.classification.document_type == "invoice":
            ctx.document = self._di.extract_invoice(ctx.file_path)
        else:
            ctx.document = self._di.extract_receipt(ctx.file_path)
        return ctx


class ValidateStep:
    """Run the deterministic VAT-format and totals-reconciliation checks."""

    name = "validate"

    def __call__(self, ctx: PipelineContext) -> PipelineContext:
        if ctx.document is None:
            raise ValueError("ValidateStep requires ctx.document; run ExtractStep first.")
        ctx.validation = validate_financial_document(ctx.document)
        return ctx


def build_default_pipeline(
    di: DocumentIntelligenceService, classifier: DocumentClassifier
) -> Pipeline:
    """The standard flow: read -> classify -> extract (routed) -> validate."""
    return Pipeline(
        [
            ReadStep(di),
            ClassifyStep(classifier),
            ExtractStep(di),
            ValidateStep(),
        ]
    )

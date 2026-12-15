"""Document processing pipeline: a context threaded through chained steps."""

from app.pipeline.base import Pipeline, PipelineContext, ProgressCallback, Step
from app.pipeline.classification import (
    DocumentClassification,
    DocumentClassifier,
    DocumentType,
)
from app.pipeline.steps import (
    ClassifyStep,
    ExtractStep,
    ReadStep,
    ValidateStep,
    build_default_pipeline,
)
from app.pipeline.validation import (
    ValidationIssue,
    ValidationReport,
    validate_financial_document,
)

__all__ = [
    # chaining core
    "Pipeline",
    "PipelineContext",
    "ProgressCallback",
    "Step",
    "build_default_pipeline",
    # steps
    "ReadStep",
    "ClassifyStep",
    "ExtractStep",
    "ValidateStep",
    # classification
    "DocumentClassification",
    "DocumentClassifier",
    "DocumentType",
    # validation
    "ValidationIssue",
    "ValidationReport",
    "validate_financial_document",
]

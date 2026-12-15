"""Document processing pipeline: a context threaded through chained steps."""

from app.pipeline.base import Pipeline, PipelineContext, ProgressCallback, Step
from app.pipeline.classification import (
    DocumentClassification,
    DocumentClassifier,
    DocumentType,
)
from app.pipeline.gl_classification import (
    GL_CATALOG,
    GeneralLedgerClassifier,
    GLAccount,
    GLClassification,
    GLCode,
)
from app.pipeline.steps import (
    ClassifyStep,
    ExtractStep,
    GLClassifyStep,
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
    "GLClassifyStep",
    # classification
    "DocumentClassification",
    "DocumentClassifier",
    "DocumentType",
    # general-ledger categorization
    "GeneralLedgerClassifier",
    "GLClassification",
    "GLAccount",
    "GL_CATALOG",
    "GLCode",
    # validation
    "ValidationIssue",
    "ValidationReport",
    "validate_financial_document",
]

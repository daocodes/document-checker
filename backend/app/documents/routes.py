"""HTTP layer for documents: validate the upload, call the service, shape the response."""

from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, File, HTTPException, Request, UploadFile, status

from app.config import APP_CONFIG
from app.documents.schemas import DocumentAnalysisResponse, GLSuggestion, ValidationResult
from app.documents.service import DocumentProcessingError, DocumentService
from app.pipeline import PipelineContext

router = APIRouter(prefix="/api/documents", tags=["documents"])


def to_response(ctx: PipelineContext, filename: str, content_type: str) -> DocumentAnalysisResponse:
    # The pipeline has finished every step here, so all results are present.
    assert ctx.classification and ctx.document and ctx.validation and ctx.gl_classification
    gl = ctx.gl_classification
    return DocumentAnalysisResponse(
        filename=filename,
        content_type=content_type,
        status="ready" if ctx.validation.ok else "needs_review",
        classification=ctx.classification,
        document=ctx.document,
        validation=ValidationResult(ok=ctx.validation.ok, issues=ctx.validation.issues),
        gl_suggestion=GLSuggestion(code=gl.gl_code, name=gl.gl_name, reasoning=gl.reasoning),
        completed_steps=ctx.completed_steps,
    )


@router.post("/analyze", response_model=DocumentAnalysisResponse, status_code=status.HTTP_200_OK)
def analyze_document(
    request: Request, file: Annotated[UploadFile, File()]
) -> DocumentAnalysisResponse:
    """Upload a PDF, JPEG, or PNG and run the full pipeline on it."""
    content_type = file.content_type or "application/octet-stream"
    suffix = APP_CONFIG.allowed_content_types.get(content_type)
    if suffix is None:
        raise HTTPException(status_code=415, detail="Use a PDF, JPEG, or PNG document.")

    content = file.file.read(APP_CONFIG.max_upload_bytes + 1)
    if not content:
        raise HTTPException(status_code=422, detail="Uploaded document is empty.")
    if len(content) > APP_CONFIG.max_upload_bytes:
        raise HTTPException(status_code=413, detail="Documents are limited to 4 MB.")

    service = DocumentService(request.app.state.pipeline)
    try:
        ctx = service.analyze(content, suffix)
    except DocumentProcessingError as error:
        raise HTTPException(status_code=502, detail=str(error)) from error

    filename = Path(file.filename or "document").name
    return to_response(ctx, filename, content_type)

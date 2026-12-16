"""Orchestration for the documents API: run one upload through the pipeline."""

import tempfile
from pathlib import Path

from app.pipeline import Pipeline, PipelineContext


class DocumentProcessingError(Exception):
    """The pipeline failed; the message says which step failed and why."""


class DocumentService:
    def __init__(self, pipeline: Pipeline) -> None:
        self._pipeline = pipeline

    def analyze(self, content: bytes, suffix: str) -> PipelineContext:
        """Write the upload to a temporary file, run the pipeline, then delete the file."""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / f"upload{suffix}"
            path.write_bytes(content)
            ctx = PipelineContext(file_path=path)
            try:
                return self._pipeline.run(ctx)
            except Exception as error:  # provider/SDK errors must not reach the routes
                step = ctx.current_step or "unknown"
                raise DocumentProcessingError(
                    f"Processing failed at step '{step}': {error}"
                ) from error

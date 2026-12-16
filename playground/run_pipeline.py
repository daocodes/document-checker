"""Playground: run the full document pipeline end-to-end and print every step.

    read (OCR)  ->  classify  ->  extract (routed)  ->  validate

Run from `backend/` (each run costs ~2 Document Intelligence calls + 1 OpenAI call):

    PLAY=../playground/run_pipeline.py
    uv run --locked --no-sync python $PLAY                         # default invoice sample
    uv run --locked --no-sync python $PLAY 08-en-total-mismatch.pdf
    uv run --locked --no-sync python $PLAY --file /path/to/doc.pdf
"""

import argparse
import sys
from pathlib import Path

REPO_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_DIR / "backend"))  # make `app` importable from the playground

from app.pipeline import (  # noqa: E402
    DocumentClassifier,
    GeneralLedgerClassifier,
    PipelineContext,
    build_default_pipeline,
)
from app.services.document_intelligence_service import (  # noqa: E402
    DocumentIntelligenceService,
)

SAMPLES = REPO_DIR / "samples" / "generated"
DEFAULT_SAMPLE = "01-en-happy-classic.pdf"


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the full document pipeline.")
    parser.add_argument("filename", nargs="?", default=DEFAULT_SAMPLE, help="sample file name")
    parser.add_argument("--file", type=Path, help="run an arbitrary file instead of a sample")
    args = parser.parse_args()

    path = args.file if args.file else SAMPLES / args.filename
    pipeline = build_default_pipeline(
        DocumentIntelligenceService(),
        DocumentClassifier(),
        GeneralLedgerClassifier(),
    )

    print(f"########## {path.name} ##########")
    ctx = pipeline.run(PipelineContext(file_path=path), verbose=True)

    print(f"\nclassified as: {ctx.classification.document_type}  "
          f"({ctx.classification.reasoning})")

    print("\n-- extracted document --")
    assert ctx.document is not None
    print(ctx.document.model_dump_json(indent=2, exclude_none=True, exclude_defaults=True))

    print("\n-- validation --")
    assert ctx.validation is not None
    if not ctx.validation.issues:
        print("  no issues: VAT formats valid and totals reconcile")
    for issue in ctx.validation.issues:
        print(f"  [{issue.severity}] {issue.code}: {issue.message}")
    print(f"=> validation ok: {ctx.validation.ok}")

    print("\n-- general ledger --")
    assert ctx.gl_classification is not None
    gl = ctx.gl_classification
    print(f"  {gl.gl_code} ({gl.gl_name})")
    print(f"  reasoning: {gl.reasoning}")


if __name__ == "__main__":
    main()

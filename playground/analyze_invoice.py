"""Playground: run one invoice through DocumentIntelligenceService and print the data model.

Run from `backend/` (each run costs one Azure analyze transaction):

    uv run --locked --no-sync python ../playground/analyze_invoice.py
    uv run --locked --no-sync python ../playground/analyze_invoice.py \
        ../samples/generated/03-de-happy-modern.pdf
    uv run --locked --no-sync python ../playground/analyze_invoice.py --json
"""

import argparse
import json
import sys
from pathlib import Path

REPO_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(
    0, str(REPO_DIR / "backend")
)  # make `app` importable from the playground

from app.services.document_intelligence_service import (  # noqa: E402
    DocumentIntelligenceService,
)

DEFAULT_SAMPLE = REPO_DIR / "samples" / "generated" / "01-en-happy-classic.pdf"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Analyze an invoice with prebuilt-invoice."
    )
    parser.add_argument("file", nargs="?", type=Path, default=DEFAULT_SAMPLE)
    parser.add_argument(
        "--json", action="store_true", help="dump the full raw AnalyzeResult"
    )
    args = parser.parse_args()

    service = DocumentIntelligenceService()
    print(f"analyzing {args.file.name} ...")
    result = service.analyze_invoice(args.file)

    if args.json:
        print(json.dumps(result.as_dict(), indent=2, ensure_ascii=False))
    else:
        print(service.describe(result))


if __name__ == "__main__":
    main()

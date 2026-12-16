"""Playground: classify a real sample document end-to-end and check the manifest.

This exercises the whole classification slice on an actual file:

    Document Intelligence (prebuilt-read)  ->  text
    text  ->  DocumentClassifier (PydanticAI)  ->  invoice | receipt
    compare the result to samples/manifest.json

Run from `backend/` (each run costs 1 Document Intelligence read + 1 OpenAI call):

    # default sample (an invoice)
    uv run --locked --no-sync python ../playground/classify_sample.py

    # a specific sample by filename
    uv run --locked --no-sync python ../playground/classify_sample.py 13-nl-fuel-receipt.png

    # every sample in the corpus (costs 13 reads + 13 OpenAI calls)
    uv run --locked --no-sync python ../playground/classify_sample.py --all
"""

import argparse
import json
import sys
from pathlib import Path

REPO_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_DIR / "backend"))  # make `app` importable from the playground

from app.pipeline import DocumentClassifier  # noqa: E402
from app.services.document_intelligence_service import (  # noqa: E402
    DocumentIntelligenceService,
)

SAMPLES = REPO_DIR / "samples" / "generated"
MANIFEST = json.loads((REPO_DIR / "samples" / "manifest.json").read_text())
DEFAULT_SAMPLE = "01-en-happy-classic.pdf"


def expected_type(filename: str) -> str | None:
    for entry in MANIFEST:
        if entry["filename"] == filename:
            return entry["document_type"]
    return None


def classify_one(
    reader: DocumentIntelligenceService, classifier: DocumentClassifier, filename: str
) -> bool:
    print(f"\n########## {filename} ##########")
    text = reader.read_text(SAMPLES / filename)
    result = classifier.classify(text)
    want = expected_type(filename)
    match = "OK  " if result.document_type == want else "DIFF"
    print(f"  got:      {result.document_type}")
    print(f"  expected: {want}   [{match}]")
    print(f"  reasoning: {result.reasoning}")
    return result.document_type == want


def main() -> None:
    parser = argparse.ArgumentParser(description="Classify sample document(s) end-to-end.")
    parser.add_argument("filename", nargs="?", default=DEFAULT_SAMPLE, help="sample file name")
    parser.add_argument("--all", action="store_true", help="classify every sample in the corpus")
    args = parser.parse_args()

    reader = DocumentIntelligenceService()
    classifier = DocumentClassifier()

    filenames = [e["filename"] for e in MANIFEST] if args.all else [args.filename]
    hits = sum(classify_one(reader, classifier, name) for name in filenames)
    print(f"\n=> {hits}/{len(filenames)} matched the manifest document_type")


if __name__ == "__main__":
    main()

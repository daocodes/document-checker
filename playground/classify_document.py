"""Playground: classify any document text as invoice or receipt.

Mirrors run_openai.py, but runs the pipeline's DocumentClassifier (PydanticAI +
structured output). Point it at any input: pass the text as arguments, read it from a
file with --file, or pipe it on stdin.

Run from `backend/` (each run costs a few tokens, a fraction of a cent):

    PLAY=../playground/classify_document.py
    uv run --locked --no-sync python $PLAY "Invoice #123 Bill To Due Date Subtotal Total"
    uv run --locked --no-sync python $PLAY --file ../some_document.txt
    echo "Fuel receipt, EURO 95, 25 L, total 60.50" | uv run --locked --no-sync python $PLAY
"""

import argparse
import sys
from pathlib import Path

REPO_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_DIR / "backend"))  # make `app` importable from the playground

from app.pipeline import DocumentClassifier  # noqa: E402

DEFAULT_TEXT = "Invoice EN-2026-1001. Bill To, VAT, Purchase Order PO-4001, Due Date, Total."


def read_text(args: argparse.Namespace) -> str:
    """Resolve the document text from --file, positional words, stdin, or the default."""
    if args.file:
        return args.file.read_text()
    if args.words:
        return " ".join(args.words)
    if not sys.stdin.isatty():  # something was piped in
        piped = sys.stdin.read().strip()
        if piped:
            return piped
    return DEFAULT_TEXT


def main() -> None:
    parser = argparse.ArgumentParser(description="Classify document text as invoice or receipt.")
    parser.add_argument("words", nargs="*", help="the document text, as plain words")
    parser.add_argument("--file", type=Path, help="read the document text from this file instead")
    args = parser.parse_args()

    text = read_text(args)
    classifier = DocumentClassifier()
    print(f"model: {classifier.MODEL}")
    print(f"input: {text!r}")
    print("-" * 40)
    result = classifier.classify(text)
    print(f"document_type: {result.document_type}")
    print(f"reasoning:     {result.reasoning}")


if __name__ == "__main__":
    main()

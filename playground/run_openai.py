"""Playground: send any prompt to the Azure OpenAI service and print the reply.

Mirrors analyze_invoice.py, but for AzureOpenAIService. Point it at any input:
pass the prompt as arguments, read it from a file with --file, or pipe it on stdin.

Run from `backend/` (each run costs a few tokens, a fraction of a cent):

    uv run --locked --no-sync python ../playground/run_openai.py "Say hello in French"
    uv run --locked --no-sync python ../playground/run_openai.py --file ../some_prompt.txt
    echo "Summarize: ..." | uv run --locked --no-sync python ../playground/run_openai.py
    uv run --locked --no-sync python ../playground/run_openai.py          # uses a default prompt
"""

import argparse
import sys
from pathlib import Path

REPO_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_DIR / "backend"))  # make `app` importable from the playground

from app.services.azure_openai_service import AzureOpenAIService  # noqa: E402

DEFAULT_PROMPT = "Reply with exactly: OK"


def read_prompt(args: argparse.Namespace) -> str:
    """Resolve the prompt from --file, positional words, stdin, or the default."""
    if args.file:
        return args.file.read_text()
    if args.words:
        return " ".join(args.words)
    if not sys.stdin.isatty():  # something was piped in
        piped = sys.stdin.read().strip()
        if piped:
            return piped
    return DEFAULT_PROMPT


def main() -> None:
    parser = argparse.ArgumentParser(description="Send a prompt to the Azure OpenAI deployment.")
    parser.add_argument("words", nargs="*", help="the prompt, as plain words")
    parser.add_argument("--file", type=Path, help="read the prompt from this file instead")
    parser.add_argument("--max-tokens", type=int, default=512, help="max output tokens")
    args = parser.parse_args()

    prompt = read_prompt(args)
    service = AzureOpenAIService()
    print(f"model:  {service.MODEL}")
    print(f"prompt: {prompt!r}")
    print("-" * 40)
    print(service.respond(prompt, max_output_tokens=args.max_tokens))


if __name__ == "__main__":
    main()

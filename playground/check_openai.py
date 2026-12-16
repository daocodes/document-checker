"""Playground: confirm the Azure OpenAI deployment answers via the v1 Responses API.

This is a one-line smoke test for the review/categorization step's provider. It
reads AZURE_OPENAI_* from backend/.env, sends a tiny prompt to the configured
deployment, and prints the reply.

Run from `backend/` (costs a few tokens, a fraction of a cent):

    uv run --locked --no-sync python ../playground/check_openai.py
"""

import sys
from pathlib import Path

REPO_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_DIR / "backend"))  # make `app` importable from the playground

from openai import OpenAI  # noqa: E402
from pydantic_settings import BaseSettings, SettingsConfigDict  # noqa: E402

BACKEND_DIR = REPO_DIR / "backend"


class OpenAISettings(BaseSettings):
    """Reads AZURE_OPENAI_ENDPOINT, _API_KEY, and _DEPLOYMENT from backend/.env."""

    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_prefix="AZURE_OPENAI_",
        extra="ignore",
    )

    endpoint: str
    api_key: str
    deployment: str


def main() -> None:
    settings = OpenAISettings()
    base_url = settings.endpoint.rstrip("/") + "/"  # the v1 surface wants a trailing slash
    client = OpenAI(base_url=base_url, api_key=settings.api_key)

    print(f"endpoint:   {base_url}")
    print(f"deployment: {settings.deployment}")
    response = client.responses.create(
        model=settings.deployment,
        input="Reply with exactly: OK",
        max_output_tokens=16,
    )
    print(f"reply:      {response.output_text!r}")


if __name__ == "__main__":
    main()

"""Minimal Azure OpenAI surface for the review/categorization step.

The deployment (model) is fixed to the one provisioned for this project. The
endpoint and API key are read from the environment (backend/.env or real
environment variables) through a pydantic-settings model, the same way the
Document Intelligence service loads its credentials.
"""

from pathlib import Path

from openai import OpenAI
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]


class AzureOpenAISettings(BaseSettings):
    """Reads AZURE_OPENAI_ENDPOINT and _API_KEY from backend/.env or the environment."""

    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_prefix="AZURE_OPENAI_",
        extra="ignore",
    )

    endpoint: str
    api_key: str


class AzureOpenAIService:
    """Sends prompts to the fixed Azure OpenAI deployment via the v1 Responses API."""

    # Hard-coded deployment: the gpt-4.1-mini deployment on invoice-review-foundry.
    MODEL = "gpt-4.1-mini"

    def __init__(self, settings: AzureOpenAISettings | None = None) -> None:
        settings = settings or AzureOpenAISettings()
        # The v1 OpenAI-compatible surface wants a trailing slash on the base URL.
        base_url = settings.endpoint.rstrip("/") + "/"
        self._client = OpenAI(base_url=base_url, api_key=settings.api_key)

    def respond(self, prompt: str, *, max_output_tokens: int = 512) -> str:
        """Send a prompt to the deployment and return the model's text reply."""
        response = self._client.responses.create(
            model=self.MODEL,
            input=prompt,
            max_output_tokens=max_output_tokens,
        )
        return response.output_text

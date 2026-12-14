"""Document classification step: decide invoice vs receipt before extraction.

This is the routing step the pipeline runs first, so it knows which Document
Intelligence model to kick off (`prebuilt-invoice` or `prebuilt-receipt`). It uses
PydanticAI with structured output against the fixed Azure OpenAI deployment, so the
model is forced to answer with a validated ``DocumentClassification`` object.

Credentials (endpoint + key) are reused from the Azure OpenAI service settings, so
they load the same way everywhere and never touch ``os.environ`` directly.
"""

from typing import Literal

from pydantic import BaseModel, Field
from pydantic_ai import Agent
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.azure import AzureProvider

from app.services.azure_openai_service import AzureOpenAISettings

DocumentType = Literal["invoice", "receipt"]

SYSTEM_PROMPT = (
    "You classify a financial document as either an invoice or a receipt.\n"
    "- invoice: a request for payment issued before/around delivery. Usually names a "
    "seller AND a buyer, an invoice number, issue and due dates, a purchase order, and "
    "payment terms.\n"
    "- receipt: proof that a payment already happened at a point of sale. Usually names "
    "only a merchant, a transaction date/time, and a paid total; no customer or due date.\n"
    "Return the single best-fitting type and one short sentence of reasoning."
)


class DocumentClassification(BaseModel):
    """Structured result of the classification step."""

    document_type: DocumentType
    reasoning: str = Field(description="One short sentence explaining the choice.")


class DocumentClassifier:
    """Classifies document text as invoice or receipt via a fixed Azure OpenAI deployment."""

    # Hard-coded deployment: the gpt-4.1-mini deployment on invoice-review-foundry.
    MODEL = "gpt-4.1-mini"

    def __init__(self, settings: AzureOpenAISettings | None = None) -> None:
        settings = settings or AzureOpenAISettings()
        model = OpenAIChatModel(
            self.MODEL,
            provider=AzureProvider(
                azure_endpoint=settings.endpoint.rstrip("/") + "/",
                api_key=settings.api_key,
            ),
        )
        self._agent = Agent(
            model,
            output_type=DocumentClassification,
            system_prompt=SYSTEM_PROMPT,
        )

    def classify(self, text: str) -> DocumentClassification:
        """Classify the given document text and return the validated result."""
        return self._agent.run_sync(text).output

"""General-ledger categorization step: pick the GL account for an extracted document.

This runs after extraction, for both invoices and receipts. It mirrors the
`classification.py` pattern: PydanticAI with structured output against the fixed Azure
OpenAI deployment, so the model must answer with a ``GLClassification`` whose ``gl_code``
is one of the fixed catalog accounts.

The catalog below is a hypothetical 10-account expense chart for this case study.
Per AGENTS.md, the categorizer receives only the document's normalized fields.
"""

from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel, Field
from pydantic_ai import Agent
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.azure import AzureProvider

from app.schemas import Invoice, Receipt
from app.services.azure_openai_service import AzureOpenAISettings


@dataclass(frozen=True)
class GLAccount:
    """One account in the fixed general-ledger catalog."""

    code: str
    name: str
    description: str


GL_CATALOG: tuple[GLAccount, ...] = (
    GLAccount("6000", "Office Supplies & Stationery", "paper, pens, printer consumables"),
    GLAccount("6100", "Software & IT Subscriptions", "SaaS, software licenses, cloud services"),
    GLAccount("6200", "Hardware & Equipment", "laptops, servers, phones, devices"),
    GLAccount("6300", "Travel & Accommodation", "flights, hotels, rail, taxis"),
    GLAccount("6400", "Fuel & Vehicle Expenses", "fuel, parking, tolls, vehicle upkeep"),
    GLAccount("6500", "Facilities & Cleaning Services", "cleaning, maintenance, rent, facilities"),
    GLAccount("6600", "Professional & Consulting Fees", "legal, accounting, consulting"),
    GLAccount("6700", "Marketing & Advertising", "ads, campaigns, events, promotion"),
    GLAccount("6800", "Utilities", "electricity, water, gas, internet, telecom"),
    GLAccount("6900", "Miscellaneous Expenses", "anything that fits none of the above"),
)

GL_CATALOG_BY_CODE: dict[str, GLAccount] = {account.code: account for account in GL_CATALOG}

GLCode = Literal[
    "6000", "6100", "6200", "6300", "6400", "6500", "6600", "6700", "6800", "6900"
]


def _catalog_lines() -> str:
    return "\n".join(f"- {a.code} {a.name}: {a.description}" for a in GL_CATALOG)


SYSTEM_PROMPT = (
    "You assign a purchase document (invoice or receipt) to exactly one general-ledger "
    "account from this fixed chart of accounts:\n"
    f"{_catalog_lines()}\n"
    "Choose the single best-fitting account code based on the vendor and what was bought. "
    "If nothing fits, use 6900. Return the account code and one short sentence of reasoning."
)


class GLClassification(BaseModel):
    """Structured result of the GL categorization step."""

    gl_code: GLCode = Field(description="The chosen general-ledger account code.")
    reasoning: str = Field(description="One short sentence explaining the choice.")

    @property
    def gl_name(self) -> str:
        """The account name, resolved from the catalog (not trusted from the model)."""
        return GL_CATALOG_BY_CODE[self.gl_code].name


def _summarize(document: Invoice | Receipt) -> str:
    """Build a short prompt from the document's normalized fields."""
    if isinstance(document, Invoice):
        vendor = document.vendor_name
        total = document.invoice_total
    else:
        vendor = document.merchant_name
        total = document.total
    line_items = [item.description for item in document.items if item.description]
    return (
        f"Vendor: {vendor or 'unknown'}\n"
        f"Line items: {'; '.join(line_items) or 'none listed'}\n"
        f"Total: {total.amount if total else 'unknown'} "
        f"{total.currency_code if total else ''}".strip()
    )


class GeneralLedgerClassifier:
    """Assigns a GL account to an extracted document via a fixed Azure OpenAI deployment."""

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
            output_type=GLClassification,
            system_prompt=SYSTEM_PROMPT,
        )

    def classify(self, document: Invoice | Receipt) -> GLClassification:
        """Pick the GL account for the document and return the validated result."""
        return self._agent.run_sync(_summarize(document)).output

"""Provider-independent value types shared by the invoice and receipt schemas.

These mirror the structured value types Azure Document Intelligence returns
(``currency`` and ``address`` fields) but carry no Azure SDK types. Monetary
amounts use ``Decimal`` so cent-level finance math stays exact.
"""

from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class Money(BaseModel):
    """A Document Intelligence ``currency`` value: amount plus its currency."""

    model_config = ConfigDict(frozen=True)

    amount: Decimal
    currency_code: str | None = None  # ISO 4217, e.g. "EUR", when Azure resolves it
    currency_symbol: str | None = None  # the symbol seen on the page, e.g. "€"


class Address(BaseModel):
    """A Document Intelligence ``address`` value, broken into its parts."""

    model_config = ConfigDict(frozen=True)

    street_address: str | None = None
    house_number: str | None = None
    road: str | None = None
    po_box: str | None = None
    unit: str | None = None
    city: str | None = None
    state: str | None = None
    postal_code: str | None = None
    country_region: str | None = None
    content: str | None = None  # the raw address text as printed

"""Provider-independent invoice schema for the Azure ``prebuilt-invoice`` model.

Field names and types follow the v4.0 (2024-11-30 GA) invoice schema. Every
field is optional: Document Intelligence only returns what it finds on the page,
and the review workflow must reason about what is missing. ``field_confidences``
keeps the per-field confidence Azure reports, so the UI can surface uncertainty.
"""

import datetime
from datetime import date

from pydantic import BaseModel, Field

from app.schemas.common import Address, Money


class InvoiceLineItem(BaseModel):
    """One row from the invoice ``Items`` array."""

    description: str | None = None
    quantity: float | None = None
    unit: str | None = None
    unit_price: Money | None = None
    amount: Money | None = None
    product_code: str | None = None
    # annotated as datetime.date so the field name "date" cannot shadow the type
    date: datetime.date | None = None
    tax: Money | None = None
    tax_rate: str | None = None  # Azure returns the invoice tax rate as a string


class InvoiceTaxDetail(BaseModel):
    """One entry from the invoice ``TaxDetails`` array."""

    amount: Money | None = None
    rate: str | None = None


class InvoicePaymentDetail(BaseModel):
    """One entry from the invoice ``PaymentDetails`` array."""

    iban: str | None = None
    swift: str | None = None
    bank_account_number: str | None = None


class Invoice(BaseModel):
    """Structured output of ``prebuilt-invoice``, normalized and SDK-free."""

    # Parties
    vendor_name: str | None = None
    vendor_tax_id: str | None = None
    vendor_address: Address | None = None
    customer_name: str | None = None
    customer_id: str | None = None
    customer_tax_id: str | None = None
    customer_address: Address | None = None
    billing_address: Address | None = None
    shipping_address: Address | None = None

    # Identity and dates
    invoice_id: str | None = None
    purchase_order: str | None = None
    invoice_date: date | None = None
    due_date: date | None = None
    service_start_date: date | None = None
    service_end_date: date | None = None
    payment_term: str | None = None

    # Amounts
    subtotal: Money | None = None
    total_discount: Money | None = None
    total_tax: Money | None = None
    invoice_total: Money | None = None
    amount_due: Money | None = None
    previous_unpaid_balance: Money | None = None

    # Collections
    items: list[InvoiceLineItem] = Field(default_factory=list)
    tax_details: list[InvoiceTaxDetail] = Field(default_factory=list)
    payment_details: list[InvoicePaymentDetail] = Field(default_factory=list)

    # Provenance: field name (as named above) -> Azure confidence in [0, 1]
    field_confidences: dict[str, float] = Field(default_factory=dict)

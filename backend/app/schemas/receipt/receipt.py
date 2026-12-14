"""Provider-independent receipt schema for the Azure ``prebuilt-receipt`` model.

Field names and types follow the v4.0 (2024-11-30 GA) receipt schema. Receipts
carry less structure than invoices (no customer, no invoice number), so most
fields are absent on a typical fuel or retail receipt. ``receipt_type`` is
Azure's own category label, e.g. ``Fuel&Energy.Gas`` for a fuel receipt.
"""

from datetime import date, time

from pydantic import BaseModel, Field

from app.schemas.common import Address, Money


class ReceiptLineItem(BaseModel):
    """One row from the receipt ``Items`` array."""

    description: str | None = None
    quantity: float | None = None
    quantity_unit: str | None = None
    price: Money | None = None
    total_price: Money | None = None
    product_code: str | None = None


class ReceiptPayment(BaseModel):
    """One entry from the receipt ``Payments`` array."""

    method: str | None = None
    amount: Money | None = None


class ReceiptTaxDetail(BaseModel):
    """One entry from the receipt ``TaxDetails`` array."""

    amount: Money | None = None
    rate: float | None = None  # Azure returns the receipt tax rate as a number
    net_amount: Money | None = None
    description: str | None = None


class Receipt(BaseModel):
    """Structured output of ``prebuilt-receipt``, normalized and SDK-free."""

    # Merchant
    merchant_name: str | None = None
    merchant_phone_number: str | None = None
    merchant_address: Address | None = None

    # Transaction
    receipt_type: str | None = None
    country_region: str | None = None
    transaction_date: date | None = None
    transaction_time: time | None = None

    # Amounts
    subtotal: Money | None = None
    total_tax: Money | None = None
    tip: Money | None = None
    total: Money | None = None

    # Collections
    items: list[ReceiptLineItem] = Field(default_factory=list)
    payments: list[ReceiptPayment] = Field(default_factory=list)
    tax_details: list[ReceiptTaxDetail] = Field(default_factory=list)

    # Provenance: field name (as named above) -> Azure confidence in [0, 1]
    field_confidences: dict[str, float] = Field(default_factory=dict)

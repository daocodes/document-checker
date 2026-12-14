"""Provider-independent Pydantic schemas for extracted financial documents."""

from app.schemas.common import Address, Money
from app.schemas.invoice import (
    Invoice,
    InvoiceLineItem,
    InvoicePaymentDetail,
    InvoiceTaxDetail,
)
from app.schemas.receipt import (
    Receipt,
    ReceiptLineItem,
    ReceiptPayment,
    ReceiptTaxDetail,
)

__all__ = [
    "Address",
    "Money",
    "Invoice",
    "InvoiceLineItem",
    "InvoicePaymentDetail",
    "InvoiceTaxDetail",
    "Receipt",
    "ReceiptLineItem",
    "ReceiptPayment",
    "ReceiptTaxDetail",
]

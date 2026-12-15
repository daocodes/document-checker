"""Deterministic validation rules for extracted financial documents.

Pure functions, no I/O and no model calls: given an ``Invoice`` or ``Receipt``, they
return a ``ValidationReport``. Two checks are implemented here:

- **EU VAT number format** — offline structure + checksum via ``python-stdnum``. This never
  claims the number is *registered* (that would need a live VIES lookup); it only says the
  number is well-formed.
- **Totals reconciliation** — subtotal + tax should equal the stated total, to the cent.

Issue codes match the vocabulary used in ``samples/manifest.json``.
"""

from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field
from stdnum.eu import vat

from app.schemas import Invoice, Money, Receipt

Severity = Literal["error", "warning"]
TOLERANCE = Decimal("0.01")


class ValidationIssue(BaseModel):
    """A single problem found during validation."""

    code: str
    message: str
    severity: Severity = "error"


class ValidationReport(BaseModel):
    """The outcome of validating one document."""

    issues: list[ValidationIssue] = Field(default_factory=list)

    @property
    def ok(self) -> bool:
        """True when nothing of ``error`` severity was found."""
        return not any(issue.severity == "error" for issue in self.issues)


def check_vat_format(vat_id: str | None, code_prefix: str) -> ValidationIssue | None:
    """Flag a present-but-malformed EU VAT number. Missing values are not checked here."""
    if not vat_id:
        return None
    if vat.is_valid(vat_id):
        return None
    return ValidationIssue(
        code=f"{code_prefix}_invalid",
        message=f"VAT number {vat_id!r} is not a valid EU VAT format.",
    )


def reconcile_totals(
    subtotal: Money | None, tax: Money | None, total: Money | None
) -> ValidationIssue | None:
    """Flag when subtotal + tax does not equal the stated total (within one cent)."""
    if subtotal is None or tax is None or total is None:
        return None
    computed = subtotal.amount + tax.amount
    if abs(computed - total.amount) <= TOLERANCE:
        return None
    return ValidationIssue(
        code="invoice_total_mismatch",
        message=(
            f"Subtotal {subtotal.amount} + tax {tax.amount} = {computed}, "
            f"but the stated total is {total.amount}."
        ),
    )


def validate_financial_document(document: Invoice | Receipt) -> ValidationReport:
    """Run the applicable checks for the document type and collect the issues."""
    issues: list[ValidationIssue | None] = []

    if isinstance(document, Invoice):
        issues.append(check_vat_format(document.vendor_tax_id, "vendor_vat_id"))
        issues.append(check_vat_format(document.customer_tax_id, "customer_vat_id"))
        issues.append(
            reconcile_totals(document.subtotal, document.total_tax, document.invoice_total)
        )
    else:  # Receipt: no VAT fields, reconcile the printed totals
        issues.append(reconcile_totals(document.subtotal, document.total_tax, document.total))

    return ValidationReport(issues=[issue for issue in issues if issue is not None])

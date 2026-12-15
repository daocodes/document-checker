"""Map Azure Document Intelligence fields into the provider-independent schemas.

This module reads Azure ``DocumentField`` objects (``value_string``, ``value_currency``,
``value_array`` ...) and builds clean ``Invoice`` / ``Receipt`` models. It is the one place
that knows the Azure field shape, so SDK details stop here and never reach the pipeline.
"""

from decimal import Decimal
from typing import Any

from app.schemas import (
    Address,
    Invoice,
    InvoiceLineItem,
    Money,
    Receipt,
    ReceiptLineItem,
)

# --- small helpers over Azure DocumentField objects ----------------------------


def _money(field: Any) -> Money | None:
    cv = field.value_currency if field else None
    if cv is None:
        return None
    return Money(
        amount=Decimal(str(cv.amount)),
        currency_code=cv.currency_code,
        currency_symbol=cv.currency_symbol,
    )


def _address(field: Any) -> Address | None:
    a = field.value_address if field else None
    if a is None:
        return None
    return Address(
        street_address=a.street_address,
        house_number=a.house_number,
        road=a.road,
        po_box=a.po_box,
        unit=a.unit,
        city=a.city,
        state=a.state,
        postal_code=a.postal_code,
        country_region=a.country_region,
        content=field.content,
    )


def _str(field: Any) -> str | None:
    return field.value_string if field else None


def _date(field: Any) -> Any:
    return field.value_date if field else None


def _time(field: Any) -> Any:
    return field.value_time if field else None


def _number(field: Any) -> float | None:
    return field.value_number if field else None


def _confidences(fields: dict) -> dict[str, float]:
    return {name: f.confidence for name, f in fields.items() if f.confidence is not None}


# --- mappers: Azure fields -> schema models ------------------------------------


def map_invoice(fields: dict) -> Invoice:
    g = fields.get
    items = []
    container = g("Items")
    for row in container.value_array if container and container.value_array else []:
        obj = row.value_object or {}
        items.append(
            InvoiceLineItem(
                description=_str(obj.get("Description")),
                quantity=_number(obj.get("Quantity")),
                unit=_str(obj.get("Unit")),
                unit_price=_money(obj.get("UnitPrice")),
                amount=_money(obj.get("Amount")),
                product_code=_str(obj.get("ProductCode")),
                date=_date(obj.get("Date")),
                tax=_money(obj.get("Tax")),
                tax_rate=_str(obj.get("TaxRate")),
            )
        )
    return Invoice(
        vendor_name=_str(g("VendorName")),
        vendor_tax_id=_str(g("VendorTaxId")),
        vendor_address=_address(g("VendorAddress")),
        customer_name=_str(g("CustomerName")),
        customer_id=_str(g("CustomerId")),
        customer_tax_id=_str(g("CustomerTaxId")),
        customer_address=_address(g("CustomerAddress")),
        billing_address=_address(g("BillingAddress")),
        shipping_address=_address(g("ShippingAddress")),
        invoice_id=_str(g("InvoiceId")),
        purchase_order=_str(g("PurchaseOrder")),
        invoice_date=_date(g("InvoiceDate")),
        due_date=_date(g("DueDate")),
        service_start_date=_date(g("ServiceStartDate")),
        service_end_date=_date(g("ServiceEndDate")),
        payment_term=_str(g("PaymentTerm")),
        subtotal=_money(g("SubTotal")),
        total_discount=_money(g("TotalDiscount")),
        total_tax=_money(g("TotalTax")),
        invoice_total=_money(g("InvoiceTotal")),
        amount_due=_money(g("AmountDue")),
        previous_unpaid_balance=_money(g("PreviousUnpaidBalance")),
        items=items,
        field_confidences=_confidences(fields),
    )


def map_receipt(fields: dict) -> Receipt:
    g = fields.get
    items = []
    container = g("Items")
    for row in container.value_array if container and container.value_array else []:
        obj = row.value_object or {}
        items.append(
            ReceiptLineItem(
                description=_str(obj.get("Description")),
                quantity=_number(obj.get("Quantity")),
                quantity_unit=_str(obj.get("QuantityUnit")),
                price=_money(obj.get("Price")),
                total_price=_money(obj.get("TotalPrice")),
                product_code=_str(obj.get("ProductCode")),
            )
        )
    return Receipt(
        merchant_name=_str(g("MerchantName")),
        merchant_phone_number=(
            g("MerchantPhoneNumber").value_phone_number if g("MerchantPhoneNumber") else None
        ),
        merchant_address=_address(g("MerchantAddress")),
        receipt_type=_str(g("ReceiptType")),
        country_region=(
            g("CountryRegion").value_country_region if g("CountryRegion") else None
        ),
        transaction_date=_date(g("TransactionDate")),
        transaction_time=_time(g("TransactionTime")),
        subtotal=_money(g("Subtotal")),
        total_tax=_money(g("TotalTax")),
        tip=_money(g("Tip")),
        total=_money(g("Total")),
        items=items,
        field_confidences=_confidences(fields),
    )

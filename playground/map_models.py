"""Playground experiment: extract real documents into the Invoice/Receipt schemas.

The mapping itself now lives in the Document Intelligence service
(`extract_invoice` / `extract_receipt`), so this script just calls it and checks the
result against the golden values in `samples/manifest.json`.

Run from `backend/` (each model run costs one Azure analyze transaction):

    # invoice sample 01 + receipt sample 13 -> 2 transactions
    uv run --locked --no-sync python ../playground/map_models.py

    # just one document
    uv run --locked --no-sync python ../playground/map_models.py --only invoice
    uv run --locked --no-sync python ../playground/map_models.py --only receipt
"""

import argparse
import json
import sys
from pathlib import Path

REPO_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_DIR / "backend"))  # make `app` importable from the playground

from app.schemas import Invoice, Money, Receipt  # noqa: E402
from app.services.document_intelligence_service import (  # noqa: E402
    DocumentIntelligenceService,
)

SAMPLES = REPO_DIR / "samples" / "generated"
MANIFEST = json.loads((REPO_DIR / "samples" / "manifest.json").read_text())
INVOICE_SAMPLE = "01-en-happy-classic.pdf"
RECEIPT_SAMPLE = "13-nl-fuel-receipt.png"


# --- normalized view + comparison against the manifest -------------------------


def _amount(money: Money | None) -> str | None:
    return f"{money.amount:.2f}" if money else None


def _iso(value) -> str | None:
    return value.isoformat() if value else None


def normalize_invoice(inv: Invoice) -> dict:
    money = inv.invoice_total or inv.subtotal
    return {
        "document_type": "invoice",
        "currency": money.currency_code if money else None,
        "vendor_name": inv.vendor_name,
        "vendor_vat_id": inv.vendor_tax_id,
        "customer_name": inv.customer_name,
        "customer_vat_id": inv.customer_tax_id,
        "invoice_number": inv.invoice_id,
        "purchase_order": inv.purchase_order,
        "invoice_date": _iso(inv.invoice_date),
        "due_date": _iso(inv.due_date),
        "subtotal": _amount(inv.subtotal),
        "total_tax": _amount(inv.total_tax),
        "invoice_total": _amount(inv.invoice_total),
    }


def normalize_receipt(rec: Receipt) -> dict:
    money = rec.total or rec.subtotal
    return {
        "document_type": "receipt",
        "currency": money.currency_code if money else None,
        "vendor_name": rec.merchant_name,
        "vendor_vat_id": None,
        "customer_name": None,
        "customer_vat_id": None,
        "invoice_number": None,
        "purchase_order": None,
        "invoice_date": _iso(rec.transaction_date),
        "due_date": None,
        "subtotal": _amount(rec.subtotal),
        "total_tax": _amount(rec.total_tax),
        "invoice_total": _amount(rec.total),
    }


def expected_for(filename: str) -> dict | None:
    for entry in MANIFEST:
        if entry["filename"] == filename:
            return entry["expected"]
    return None


def compare(normalized: dict, filename: str) -> None:
    expected = expected_for(filename)
    if expected is None:
        print("  (no manifest entry to compare against)")
        return
    hits = 0
    for key, got in normalized.items():
        want = expected.get(key)
        mark = "OK " if str(got) == str(want) else "DIFF"
        if mark == "OK ":
            hits += 1
        print(f"  [{mark}] {key:16} got={got!r:30} want={want!r}")
    print(f"  -> {hits}/{len(normalized)} normalized fields match the manifest")


def run_invoice(service: DocumentIntelligenceService) -> None:
    path = SAMPLES / INVOICE_SAMPLE
    print(f"\n########## INVOICE: {path.name} ##########")
    invoice = service.extract_invoice(path)
    print("\n-- mapped Invoice model --")
    print(invoice.model_dump_json(indent=2, exclude_none=True, exclude_defaults=True))
    print("\n-- normalized vs manifest --")
    compare(normalize_invoice(invoice), path.name)


def run_receipt(service: DocumentIntelligenceService) -> None:
    path = SAMPLES / RECEIPT_SAMPLE
    print(f"\n########## RECEIPT: {path.name} ##########")
    receipt = service.extract_receipt(path)
    print("\n-- mapped Receipt model --")
    print(receipt.model_dump_json(indent=2, exclude_none=True, exclude_defaults=True))
    print("\n-- normalized vs manifest --")
    compare(normalize_receipt(receipt), path.name)


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract Azure output into the schema models.")
    parser.add_argument("--only", choices=["invoice", "receipt"], help="run just one document")
    args = parser.parse_args()

    service = DocumentIntelligenceService()
    if args.only != "receipt":
        run_invoice(service)
    if args.only != "invoice":
        run_receipt(service)


if __name__ == "__main__":
    main()

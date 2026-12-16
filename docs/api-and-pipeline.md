# API endpoints and the document pipeline

This document describes the Invoice Review HTTP API as it exists on the development branch,
and explains step by step what happens when a document is uploaded.

The API is a small FastAPI application. It does not store anything: each upload is analyzed
and the result is returned in the same response.

## Running it

From the repo root, start the API and the frontend together:

```bash
./dev.sh
```

| What | Where |
|------|-------|
| API | `http://localhost:8000` |
| Interactive API docs (Swagger UI) | `http://localhost:8000/docs` |
| OpenAPI JSON | `http://localhost:8000/openapi.json` |
| Frontend | `http://localhost:5173` |

To run only the API: `cd backend && uv run --locked --no-sync uvicorn app.main:create_app --factory --reload`.

The API accepts browser requests from `http://localhost:5173` only (CORS, set in
`backend/app/config.py`).

---

## Endpoint summary

| Method | Path | Purpose | Calls Azure? |
|--------|------|---------|--------------|
| `GET` | `/health` | Check that the API is running | No |
| `GET` | `/api/accounting/gl-accounts` | List the 10 general-ledger accounts | No |
| `POST` | `/api/documents/analyze` | Upload a document and run the full pipeline | Yes |

---

## `GET /health`

Confirms the server is up. Useful before uploading, or in scripts.

```bash
curl http://localhost:8000/health
```

Response `200`:

```json
{ "status": "ok" }
```

---

## `GET /api/accounting/gl-accounts`

Returns the fixed chart of accounts that the pipeline chooses from when it suggests a GL
account. The frontend can use it to show account names, for example in a dropdown.

```bash
curl http://localhost:8000/api/accounting/gl-accounts
```

Response `200`, a list of 10 accounts:

```json
[
  { "code": "6000", "name": "Office Supplies & Stationery", "description": "paper, pens, printer consumables" },
  { "code": "6100", "name": "Software & IT Subscriptions", "description": "SaaS, software licenses, cloud services" },
  { "code": "6200", "name": "Hardware & Equipment", "description": "laptops, servers, phones, devices" },
  { "code": "6300", "name": "Travel & Accommodation", "description": "flights, hotels, rail, taxis" },
  { "code": "6400", "name": "Fuel & Vehicle Expenses", "description": "fuel, parking, tolls, vehicle upkeep" },
  { "code": "6500", "name": "Facilities & Cleaning Services", "description": "cleaning, maintenance, rent, facilities" },
  { "code": "6600", "name": "Professional & Consulting Fees", "description": "legal, accounting, consulting" },
  { "code": "6700", "name": "Marketing & Advertising", "description": "ads, campaigns, events, promotion" },
  { "code": "6800", "name": "Utilities", "description": "electricity, water, gas, internet, telecom" },
  { "code": "6900", "name": "Miscellaneous Expenses", "description": "anything that fits none of the above" }
]
```

The catalog is defined in `backend/app/pipeline/gl_classification.py` (`GL_CATALOG`).

---

## `POST /api/documents/analyze`

Uploads one invoice or receipt and runs the whole pipeline on it. This is the endpoint the
frontend calls when you press **Start pipeline**.

### Request

A `multipart/form-data` body with one field named `file`.

| Rule | Value |
|------|-------|
| Accepted types | `application/pdf`, `image/jpeg`, `image/png` |
| Maximum size | 4 MB (the Azure Document Intelligence free-tier limit) |

```bash
curl -F file=@samples/generated/01-en-happy-classic.pdf http://localhost:8000/api/documents/analyze
```

In the frontend, `analyzeDocument()` in `frontend/src/lib/api.ts` sends the same request with
`fetch` and `FormData`.

### Response `200`

Example for `01-en-happy-classic.pdf`, trimmed: the real `document` object also contains every
other schema field (most are `null`), the line items, and per-field confidences.

```json
{
  "filename": "01-en-happy-classic.pdf",
  "content_type": "application/pdf",
  "status": "ready",
  "classification": {
    "document_type": "invoice",
    "reasoning": "The document is titled 'INVOICE' and includes an invoice number, ..."
  },
  "document": {
    "vendor_name": "Bright Spark Europe S.A.S.",
    "vendor_tax_id": "FR61954506077",
    "customer_name": "Northstar Facilities B.V.",
    "customer_tax_id": "NL00449544B01",
    "invoice_id": "EN-2026-1001",
    "purchase_order": "PO-4001",
    "invoice_date": "2026-07-01",
    "due_date": "2026-07-31",
    "subtotal":      { "amount": "100.0", "currency_code": "EUR", "currency_symbol": "EUR" },
    "total_tax":     { "amount": "21.0",  "currency_code": "EUR", "currency_symbol": "EUR" },
    "invoice_total": { "amount": "121.0", "currency_code": "EUR", "currency_symbol": "EUR" },
    "items": [ { "description": "Facility service item 1", "quantity": 1.0, "amount": { "amount": "25.0", "currency_code": "EUR", "currency_symbol": "EUR" } } ],
    "field_confidences": { "InvoiceId": 0.984, "VendorName": 0.747 }
  },
  "validation": { "ok": true, "issues": [] },
  "gl_suggestion": {
    "code": "6500",
    "name": "Facilities & Cleaning Services",
    "reasoning": "The items are facility services, ..."
  },
  "completed_steps": ["read", "classify", "extract", "validate", "gl_classify"]
}
```

### Response fields

| Field | Type | Meaning |
|-------|------|---------|
| `filename` | string | The uploaded file's name |
| `content_type` | string | The uploaded file's type |
| `status` | `"ready"` or `"needs_review"` | `needs_review` when validation found at least one error |
| `classification.document_type` | `"invoice"` or `"receipt"` | What the classifier decided |
| `classification.reasoning` | string | One sentence explaining that decision |
| `document` | object | The extracted fields. Invoice fields if it is an invoice (`vendor_name`, `invoice_total`, ...), receipt fields if it is a receipt (`merchant_name`, `total`, ...) |
| `validation.ok` | boolean | `false` when any issue has severity `error` |
| `validation.issues` | list | Each issue has a `code`, a readable `message`, and a `severity` |
| `gl_suggestion` | object | The suggested ledger account: `code`, `name` (looked up from the catalog), `reasoning` |
| `completed_steps` | list | The pipeline steps that ran, in order |

Money is sent as `{ "amount": "121.0", "currency_code": "EUR", ... }`. The amount is a string
on purpose: it is a `Decimal` on the backend, and sending it as text keeps cents exact.

Use `classification.document_type` to know which shape `document` has. The two shapes are
`Invoice` (`backend/app/schemas/invoice/invoice.py`) and `Receipt`
(`backend/app/schemas/receipt/receipt.py`).

### Errors

Every error response has the form `{ "detail": "<message>" }`.

| Status | When | `detail` |
|--------|------|----------|
| `415` | The file is not a PDF, JPEG, or PNG | `Use a PDF, JPEG, or PNG document.` |
| `422` | The file is empty | `Uploaded document is empty.` |
| `413` | The file is larger than 4 MB | `Documents are limited to 4 MB.` |
| `502` | Azure or the pipeline failed | `Processing failed at step '<step>': <reason>` |

The `502` message names the step that failed, for example `Processing failed at step 'extract': ...`.
The frontend shows this message on the upload screen.

### Cost

One upload makes about 4 Azure calls: 2 to Document Intelligence (read, then invoice or receipt
extraction) and 2 to Azure OpenAI (document classification, then GL classification). It
usually takes 10 to 20 seconds.

---

## How a request flows through the code

```mermaid
sequenceDiagram
    participant UI as Frontend (React)
    participant R as documents/routes.py
    participant S as documents/service.py
    participant P as Pipeline
    participant DI as Azure Document Intelligence
    participant AI as Azure OpenAI

    UI->>R: POST /api/documents/analyze (file)
    R->>R: check type, size, not empty
    R->>S: analyze(bytes, suffix)
    S->>S: write a temporary file
    S->>P: run(PipelineContext)
    P->>DI: read (prebuilt-read)
    P->>AI: classify (invoice or receipt)
    P->>DI: extract (prebuilt-invoice or prebuilt-receipt)
    P->>P: validate (no Azure call)
    P->>AI: GL classify
    P-->>S: finished context
    S->>S: delete the temporary file
    S-->>R: context
    R-->>UI: DocumentAnalysisResponse (JSON)
```

1. **The frontend sends the file.** `analyzeDocument()` posts it as form data.
2. **The route checks the upload** (`backend/app/documents/routes.py`). Wrong type, empty, or
   too large is rejected immediately, before any Azure call. This is why those errors cost nothing.
3. **The service runs the pipeline** (`backend/app/documents/service.py`). The Azure services
   read from a file path, so the service writes the bytes to a temporary folder, runs the
   pipeline, and deletes the folder afterwards, even if something fails. If any step raises an
   error, the service turns it into a `DocumentProcessingError` that names the step. The route
   turns that into a `502`.
4. **The route builds the response** from the finished pipeline context.

The pipeline is built once, when the server starts (`create_app()` in `backend/app/main.py`),
and stored on `app.state.pipeline`. Every request reuses it, so the Azure clients are not
recreated for each upload.

---

## How the pipeline works

The pipeline lives in `backend/app/pipeline/`. It is a list of steps that run in order. They
pass one shared object between them, the **pipeline context**.

### The pipeline context

`PipelineContext` (`backend/app/pipeline/base.py`) starts with only the file path. Each step
reads what earlier steps wrote and adds its own result:

| Field | Filled in by |
|-------|--------------|
| `file_path` | The service, before the pipeline starts |
| `text` | `read` |
| `classification` | `classify` |
| `document` | `extract` |
| `validation` | `validate` |
| `gl_classification` | `gl_classify` |
| `current_step` | The pipeline, while a step is running |
| `completed_steps` | The pipeline, after each step finishes |

`Pipeline.run()` loops over the steps. Before each one it sets `current_step`, and after it
finishes it adds the name to `completed_steps`. That is how a failure can say which step it
happened in, and how the response can list `completed_steps`.

### The five steps

The order is set in `build_default_pipeline()` (`backend/app/pipeline/steps.py`).

| # | Step | What it does | Uses | Writes |
|---|------|--------------|------|--------|
| 1 | `read` | Turns the file into plain text (OCR) | Document Intelligence `prebuilt-read` | `text` |
| 2 | `classify` | Decides invoice or receipt from the text | Azure OpenAI `gpt-4.1-mini` | `classification` |
| 3 | `extract` | Runs the matching extraction model and maps the result into the `Invoice` or `Receipt` schema | Document Intelligence `prebuilt-invoice` or `prebuilt-receipt` | `document` |
| 4 | `validate` | Checks VAT number formats and that the totals add up | Local code only | `validation` |
| 5 | `gl_classify` | Picks one of the 10 ledger accounts | Azure OpenAI `gpt-4.1-mini` | `gl_classification` |

Each step refuses to run if the step it depends on has not run yet. For example, `extract`
raises an error if there is no `classification`.

**1. Read.** `DocumentIntelligenceService.read_text()` uses `prebuilt-read`, the cheapest
Document Intelligence model, because at this point the pipeline only needs the text to decide
what kind of document it is.

**2. Classify.** `DocumentClassifier` (`classification.py`) uses PydanticAI with structured
output. The model has to answer with a `DocumentClassification` object whose `document_type` can
only be `"invoice"` or `"receipt"`, so the next step can rely on that value.

**3. Extract.** `ExtractStep` is where the pipeline branches. For an invoice it calls
`extract_invoice()`, for a receipt `extract_receipt()`. Both are in
`DocumentIntelligenceService`. The mapping from Azure's field format to the clean schemas is in
`backend/app/services/_document_mapping.py`, so no Azure-specific types leave the service.

**4. Validate.** `validate_financial_document()` (`validation.py`) is plain Python with no
Azure calls, so the same input always gives the same result:

| Check | Applies to | Issue code |
|-------|-----------|------------|
| Vendor VAT number has a valid EU format and checksum | Invoices, when a vendor VAT number is present | `vendor_vat_id_invalid` |
| Customer VAT number has a valid EU format and checksum | Invoices, when a customer VAT number is present | `customer_vat_id_invalid` |
| Subtotal + VAT equals the total, within one cent | Invoices and receipts, when all three amounts are present | `invoice_total_mismatch` |

The VAT check uses `python-stdnum` offline. It confirms the number is well formed, not that it is
registered: that would need a live lookup in the EU VIES service, which this project does not do.
A missing VAT number is not flagged yet. All issues currently have severity `error`, so any issue
makes the status `needs_review`.

**5. GL classify.** `GeneralLedgerClassifier` (`gl_classification.py`) sends the model a short
summary built from the extracted fields (vendor or merchant, line-item descriptions, total), not
the raw text. The model can only answer with one of the 10 account codes. The account name in the
response is looked up from the catalog in code, not taken from the model.

### Adding a step

A step is any object with a `name` and a `__call__(ctx)` that returns the context. To add one:
write the class in `steps.py`, add a field for its result to `PipelineContext` if needed, and
put it in the list in `build_default_pipeline()`. To return its result to the frontend, add a
field to `DocumentAnalysisResponse` in `backend/app/documents/schemas.py` and fill it in
`to_response()` in `routes.py`.

---

## Where the code lives

| Concern | File |
|---------|------|
| App setup, CORS, `/health` | `backend/app/main.py` |
| Upload rules (types, size, allowed origin) | `backend/app/config.py` |
| Documents endpoint | `backend/app/documents/routes.py` |
| Runs the pipeline on an upload | `backend/app/documents/service.py` |
| Response shapes | `backend/app/documents/schemas.py` |
| GL accounts endpoint | `backend/app/accounting/routes.py` |
| Pipeline, context, steps | `backend/app/pipeline/base.py`, `steps.py` |
| Classifiers | `backend/app/pipeline/classification.py`, `gl_classification.py` |
| Validation rules | `backend/app/pipeline/validation.py` |
| Azure Document Intelligence and field mapping | `backend/app/services/document_intelligence_service.py`, `_document_mapping.py` |
| Invoice and receipt schemas | `backend/app/schemas/` |
| Frontend API client and types | `frontend/src/lib/api.ts`, `types.ts` |

## Current limitations

- **Nothing is saved.** There is no database, so there is no list of past documents, and the
  uploaded file is deleted after analysis.
- **Progress in the frontend is estimated.** The API returns one response at the end, so the
  processing screen advances through the steps on a timer. Real progress would need a streaming
  endpoint that reports each step as `Pipeline.run()` reaches it.
- **Each upload waits for the whole pipeline.** The request stays open for 10 to 20 seconds and
  returns nothing until every step is done.

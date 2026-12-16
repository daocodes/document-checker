// Mirrors backend/app/documents/schemas.py (DocumentAnalysisResponse).

export type DocumentType = 'invoice' | 'receipt'
export type DocumentStatus = 'ready' | 'needs_review'

// Decimal amounts arrive as strings so cents stay exact.
export interface Money {
  amount: string
  currency_code: string | null
  currency_symbol: string | null
}

export interface ValidationIssue {
  code: string
  message: string
  severity: 'error' | 'warning'
}

export interface InvoiceDocument {
  vendor_name: string | null
  vendor_tax_id: string | null
  customer_name: string | null
  customer_tax_id: string | null
  invoice_id: string | null
  purchase_order: string | null
  invoice_date: string | null
  due_date: string | null
  subtotal: Money | null
  total_tax: Money | null
  invoice_total: Money | null
}

export interface ReceiptDocument {
  merchant_name: string | null
  transaction_date: string | null
  subtotal: Money | null
  total_tax: Money | null
  total: Money | null
}

export interface DocumentAnalysis {
  filename: string
  content_type: string
  status: DocumentStatus
  classification: { document_type: DocumentType; reasoning: string }
  document: InvoiceDocument | ReceiptDocument
  validation: { ok: boolean; issues: ValidationIssue[] }
  gl_suggestion: { code: string; name: string; reasoning: string }
  completed_steps: string[]
}

import type { DocumentAnalysis, InvoiceDocument, Money, ReceiptDocument } from '../lib/types'
import { Button } from './ui/Button'
import { Card, CardContent, CardHeader } from './ui/Card'

function formatMoney(money: Money | null): string {
  if (!money) return '—'
  return `${money.amount} ${money.currency_code ?? ''}`.trim()
}

function keyFields(result: DocumentAnalysis): [string, string][] {
  if (result.classification.document_type === 'invoice') {
    const doc = result.document as InvoiceDocument
    return [
      ['Vendor', doc.vendor_name ?? '—'],
      ['Vendor VAT', doc.vendor_tax_id ?? '—'],
      ['Customer', doc.customer_name ?? '—'],
      ['Invoice number', doc.invoice_id ?? '—'],
      ['Purchase order', doc.purchase_order ?? '—'],
      ['Invoice date', doc.invoice_date ?? '—'],
      ['Subtotal', formatMoney(doc.subtotal)],
      ['VAT', formatMoney(doc.total_tax)],
      ['Total', formatMoney(doc.invoice_total)],
    ]
  }
  const doc = result.document as ReceiptDocument
  return [
    ['Merchant', doc.merchant_name ?? '—'],
    ['Date', doc.transaction_date ?? '—'],
    ['Subtotal', formatMoney(doc.subtotal)],
    ['VAT', formatMoney(doc.total_tax)],
    ['Total', formatMoney(doc.total)],
  ]
}

export function ResultStep({ result, onRestart }: { result: DocumentAnalysis; onRestart: () => void }) {
  const needsReview = result.status === 'needs_review'

  return (
    <main className="mx-auto max-w-3xl px-6 py-10">
      <p className="text-sm text-zinc-500">Step 3 of 3</p>
      <div className="mt-1 flex flex-wrap items-center gap-3">
        <h1 className="text-2xl font-semibold tracking-tight">{result.filename}</h1>
        <span
          className={`rounded-full px-2.5 py-0.5 text-xs font-medium ${
            needsReview ? 'bg-amber-100 text-amber-800' : 'bg-emerald-100 text-emerald-800'
          }`}
        >
          {needsReview ? 'Needs review' : 'Ready'}
        </span>
      </div>
      <p className="mt-2 text-sm text-zinc-600">
        Classified as <span className="font-medium capitalize">{result.classification.document_type}</span>:{' '}
        {result.classification.reasoning}
      </p>

      <Card className="mt-6">
        <CardHeader>
          <h2 className="text-sm font-medium text-zinc-900">Validation</h2>
        </CardHeader>
        <CardContent>
          {result.validation.issues.length === 0 ? (
            <p className="text-sm text-emerald-700">No issues: VAT formats are valid and totals reconcile.</p>
          ) : (
            <ul className="space-y-2">
              {result.validation.issues.map((issue) => (
                <li key={issue.code} className="rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-800">
                  <span className="font-mono text-xs">{issue.code}</span>
                  <p className="mt-1">{issue.message}</p>
                </li>
              ))}
            </ul>
          )}
        </CardContent>
      </Card>

      <Card className="mt-4">
        <CardHeader>
          <h2 className="text-sm font-medium text-zinc-900">Suggested GL account</h2>
        </CardHeader>
        <CardContent>
          <p className="text-sm font-medium">
            {result.gl_suggestion.code} · {result.gl_suggestion.name}
          </p>
          <p className="mt-1 text-sm text-zinc-500">{result.gl_suggestion.reasoning}</p>
        </CardContent>
      </Card>

      <Card className="mt-4">
        <CardHeader>
          <h2 className="text-sm font-medium text-zinc-900">Extracted fields</h2>
        </CardHeader>
        <CardContent>
          <dl className="grid grid-cols-[160px_1fr] gap-y-2 text-sm">
            {keyFields(result).map(([label, value]) => (
              <div key={label} className="contents">
                <dt className="text-zinc-500">{label}</dt>
                <dd className="text-zinc-900">{value}</dd>
              </div>
            ))}
          </dl>
        </CardContent>
      </Card>

      <Button onClick={onRestart} className="mt-6">
        Review another document
      </Button>
    </main>
  )
}

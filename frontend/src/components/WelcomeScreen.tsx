import { PIPELINE_STEPS } from '../lib/pipeline-steps'
import { Button } from './ui/Button'
import { Card, CardContent, CardHeader } from './ui/Card'

export function WelcomeScreen({ onStart }: { onStart: () => void }) {
  return (
    <main className="mx-auto flex min-h-screen max-w-3xl items-center px-6 py-12">
      <Card className="w-full">
        <CardHeader className="border-b border-zinc-100 p-8 sm:p-10">
          <p className="text-sm font-medium text-zinc-500">Invoice Review</p>
          <h1 className="pt-2 text-3xl font-semibold tracking-tight text-zinc-950">Document review</h1>
          <p className="max-w-xl pt-1 text-base leading-7 text-zinc-600">
            Upload an invoice or receipt. The pipeline reads it, classifies it, extracts the fields,
            checks VAT numbers and totals, and suggests a general-ledger account.
          </p>
          <div className="pt-5">
            <Button onClick={onStart}>Review a document</Button>
          </div>
        </CardHeader>
        <CardContent className="p-8 sm:p-10">
          <h2 className="text-sm font-medium text-zinc-900">What the pipeline does</h2>
          <ol className="mt-5 divide-y divide-zinc-100">
            {PIPELINE_STEPS.map((step, index) => (
              <li
                key={step.name}
                className="grid gap-2 py-4 first:pt-0 last:pb-0 sm:grid-cols-[32px_160px_1fr] sm:items-start"
              >
                <span className="flex h-7 w-7 items-center justify-center rounded-md bg-zinc-100 text-xs font-medium text-zinc-700">
                  {index + 1}
                </span>
                <span className="text-sm font-medium text-zinc-900">{step.title}</span>
                <span className="text-sm leading-6 text-zinc-500">{step.description}</span>
              </li>
            ))}
          </ol>
        </CardContent>
      </Card>
    </main>
  )
}

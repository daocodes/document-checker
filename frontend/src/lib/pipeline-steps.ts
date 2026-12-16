// The backend pipeline steps, in order (backend/app/pipeline/steps.py).
export const PIPELINE_STEPS = [
  { name: 'read', title: 'Read document', description: 'OCR the file into text.' },
  { name: 'classify', title: 'Classify', description: 'Decide whether it is an invoice or a receipt.' },
  { name: 'extract', title: 'Extract fields', description: 'Run the matching Document Intelligence model.' },
  { name: 'validate', title: 'Validate', description: 'Check EU VAT formats and reconcile totals.' },
  { name: 'gl_classify', title: 'Suggest GL account', description: 'Pick one of the 10 ledger accounts.' },
] as const

/**
 * The API answers once, at the end, so this is an estimate of which step is running,
 * based on elapsed time. It never claims the last step is done before the response arrives.
 */
export function estimatedStepAt(elapsedMs: number): number {
  const index = Math.floor(elapsedMs / 4000)
  return Math.min(index, PIPELINE_STEPS.length - 1)
}

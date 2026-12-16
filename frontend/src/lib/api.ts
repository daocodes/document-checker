import { apiBaseUrl } from './env'
import type { DocumentAnalysis } from './types'

export class ApiError extends Error {
  readonly status: number

  constructor(status: number, message: string) {
    super(message)
    this.status = status
  }
}

async function readErrorDetail(response: Response): Promise<string> {
  try {
    const body: unknown = await response.json()
    if (body && typeof body === 'object' && 'detail' in body && typeof body.detail === 'string') {
      return body.detail
    }
  } catch {
    // Not JSON; fall through to the generic message.
  }
  return `Request failed with status ${response.status}.`
}

/** Upload a file and run the full pipeline: read, classify, extract, validate, GL. */
export async function analyzeDocument(file: File): Promise<DocumentAnalysis> {
  const form = new FormData()
  form.append('file', file)

  let response: Response
  try {
    response = await fetch(`${apiBaseUrl}/api/documents/analyze`, { method: 'POST', body: form })
  } catch {
    throw new ApiError(0, `Could not reach the API at ${apiBaseUrl}. Is the backend running?`)
  }

  if (!response.ok) {
    throw new ApiError(response.status, await readErrorDetail(response))
  }
  return (await response.json()) as DocumentAnalysis
}

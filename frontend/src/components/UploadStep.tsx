import { useRef, useState } from 'react'
import { Button } from './ui/Button'
import { Card, CardContent, CardHeader } from './ui/Card'

interface UploadStepProps {
  file: File | null
  error: string | null
  onChoose: (file: File) => void
  onProcess: () => void
  onBack: () => void
}

// Same rules the API enforces (backend/app/config.py).
const maxBytes = 4 * 1024 * 1024
const accepted = ['application/pdf', 'image/jpeg', 'image/png']

export function UploadStep({ file, error, onChoose, onProcess, onBack }: UploadStepProps) {
  const inputRef = useRef<HTMLInputElement>(null)
  const [localError, setLocalError] = useState<string | null>(null)

  function choose(next?: File) {
    if (!next) return
    if (!accepted.includes(next.type)) {
      setLocalError('Choose a PDF, JPEG, or PNG document.')
      return
    }
    if (next.size > maxBytes) {
      setLocalError('Documents are limited to 4 MB.')
      return
    }
    setLocalError(null)
    onChoose(next)
  }

  const message = localError ?? error

  return (
    <main className="mx-auto max-w-3xl px-6 py-10">
      <Button onClick={onBack} variant="ghost" size="sm" className="-ml-3">
        ← Back
      </Button>
      <p className="mt-5 text-sm text-zinc-500">Step 1 of 3</p>
      <h1 className="mt-1 text-2xl font-semibold tracking-tight">Choose an invoice or receipt</h1>
      <p className="mt-1 text-sm text-zinc-600">
        Nothing is sent to Azure until you press “Start pipeline”.
      </p>

      <div className="mt-6">
        {file ? (
          <Card>
            <CardHeader>
              <p className="text-sm font-medium text-zinc-900">Ready to process</p>
              <p className="break-all pt-2 text-sm font-medium">{file.name}</p>
              <p className="text-sm text-zinc-500">
                {(file.size / 1024).toFixed(0)} KB · {file.type}
              </p>
            </CardHeader>
            <CardContent className="flex flex-wrap gap-3">
              <Button onClick={onProcess}>Start pipeline</Button>
              <Button onClick={() => inputRef.current?.click()} variant="outline">
                Choose a different file
              </Button>
            </CardContent>
          </Card>
        ) : (
          <button
            type="button"
            onClick={() => inputRef.current?.click()}
            onDragOver={(event) => event.preventDefault()}
            onDrop={(event) => {
              event.preventDefault()
              choose(event.dataTransfer.files[0])
            }}
            className="flex min-h-[320px] w-full flex-col items-center justify-center rounded-xl border border-dashed border-zinc-300 bg-white p-10 text-center transition hover:border-zinc-500 hover:bg-zinc-50"
          >
            <span className="flex h-10 w-10 items-center justify-center rounded-lg border border-zinc-200 bg-zinc-50 text-lg text-zinc-600">
              ↑
            </span>
            <span className="mt-4 font-medium">Drop an invoice or receipt here</span>
            <span className="mt-1 text-sm text-zinc-500">
              or click to browse · PDF, JPEG, or PNG · maximum 4 MB
            </span>
          </button>
        )}
      </div>

      {message && (
        <div role="alert" className="mt-5 rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-800">
          {message}
        </div>
      )}
      <input
        ref={inputRef}
        type="file"
        className="sr-only"
        accept={accepted.join(',')}
        onChange={(event) => {
          choose(event.target.files?.[0])
          event.target.value = '' // allow choosing the same file again
        }}
      />
    </main>
  )
}

import { useEffect, useState } from 'react'
import { PIPELINE_STEPS, estimatedStepAt } from '../lib/pipeline-steps'
import { Card } from './ui/Card'

export function ProcessingStep({ filename }: { filename: string }) {
  const [elapsedMs, setElapsedMs] = useState(0)

  useEffect(() => {
    const startedAt = Date.now()
    const timer = window.setInterval(() => setElapsedMs(Date.now() - startedAt), 250)
    return () => window.clearInterval(timer)
  }, [])

  const activeIndex = estimatedStepAt(elapsedMs)

  return (
    <main className="mx-auto flex min-h-[70vh] max-w-2xl items-center justify-center px-6 py-12">
      <Card className="w-full p-8 sm:p-10">
        <div className="flex justify-center">
          <div
            className="h-9 w-9 animate-spin rounded-full border-2 border-zinc-200 border-t-zinc-800"
            aria-hidden="true"
          />
        </div>
        <p className="mt-6 text-center text-sm text-zinc-500">Step 2 of 3</p>
        <h1 className="mt-1 text-center text-2xl font-semibold tracking-tight">Running the pipeline</h1>
        <p className="mt-2 text-center text-sm text-zinc-600">
          <span className="font-medium text-zinc-800">{filename}</span> · {Math.floor(elapsedMs / 1000)}s
        </p>

        <ol className="mx-auto mt-8 max-w-lg space-y-2" aria-label="Pipeline progress">
          {PIPELINE_STEPS.map((step, index) => {
            const done = index < activeIndex
            const active = index === activeIndex
            return (
              <li
                key={step.name}
                className={`flex gap-4 rounded-lg border p-4 ${
                  active ? 'border-zinc-300 bg-zinc-50' : 'border-zinc-200 bg-white'
                }`}
              >
                <span
                  className={`mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-full text-xs font-medium ${
                    done
                      ? 'bg-zinc-900 text-white'
                      : active
                        ? 'border border-zinc-300 bg-white'
                        : 'bg-zinc-100 text-zinc-500'
                  }`}
                >
                  {done ? '✓' : active ? (
                    <span
                      className="h-3 w-3 animate-spin rounded-full border border-zinc-300 border-t-zinc-900"
                      aria-hidden="true"
                    />
                  ) : (
                    index + 1
                  )}
                </span>
                <div>
                  <p className={`text-sm font-medium ${done || active ? 'text-zinc-900' : 'text-zinc-500'}`}>
                    {step.title}
                  </p>
                  <p className="mt-1 text-sm text-zinc-500">{step.description}</p>
                </div>
              </li>
            )
          })}
        </ol>
        <p aria-live="polite" className="mt-6 text-center text-xs text-zinc-500">
          Estimated step: {PIPELINE_STEPS[activeIndex].title}
        </p>
      </Card>
    </main>
  )
}

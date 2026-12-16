import { useState } from 'react'
import { ProcessingStep } from './components/ProcessingStep'
import { ResultStep } from './components/ResultStep'
import { UploadStep } from './components/UploadStep'
import { WelcomeScreen } from './components/WelcomeScreen'
import { analyzeDocument } from './lib/api'
import type { DocumentAnalysis } from './lib/types'

type Screen = 'welcome' | 'upload' | 'processing' | 'result'

export default function App() {
  const [screen, setScreen] = useState<Screen>('welcome')
  const [file, setFile] = useState<File | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [result, setResult] = useState<DocumentAnalysis | null>(null)

  async function startPipeline() {
    if (!file) return
    setError(null)
    setScreen('processing')
    try {
      setResult(await analyzeDocument(file))
      setScreen('result')
    } catch (reason: unknown) {
      // Back to the upload screen with the API's message (e.g. 415, 413, 502).
      setError(reason instanceof Error ? reason.message : 'The pipeline failed.')
      setScreen('upload')
    }
  }

  function restart() {
    setFile(null)
    setResult(null)
    setError(null)
    setScreen('upload')
  }

  if (screen === 'welcome') {
    return <WelcomeScreen onStart={() => setScreen('upload')} />
  }
  if (screen === 'processing' && file) {
    return <ProcessingStep filename={file.name} />
  }
  if (screen === 'result' && result) {
    return <ResultStep result={result} onRestart={restart} />
  }
  return (
    <UploadStep
      file={file}
      error={error}
      onChoose={(next) => {
        setFile(next)
        setError(null)
      }}
      onProcess={() => void startPipeline()}
      onBack={() => setScreen('welcome')}
    />
  )
}

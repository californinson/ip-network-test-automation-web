import { useEffect, useState } from 'react'
import { checkBackend } from './api'
import type { PlatformVersion } from './api'
import Demo from './features/demo/Demo'
import Pilot from './features/pilot/Pilot'
import './styles.css'

type Connectivity =
  | { state: 'checking' }
  | { state: 'connected'; version: PlatformVersion }
  | { state: 'error'; message: string }

export default function App() {
  const [showPilot, setShowPilot] = useState(false)
  const [connectivity, setConnectivity] = useState<Connectivity>({ state: 'checking' })

  useEffect(() => {
    const controller = new AbortController()
    let active = true
    const timeout = window.setTimeout(() => controller.abort(), 5_000)

    checkBackend(controller.signal)
      .then((version) => {
        if (active) setConnectivity({ state: 'connected', version })
      })
      .catch((error: unknown) => {
        if (!active) return
        const message = controller.signal.aborted
          ? 'The backend did not respond within 5 seconds.'
          : error instanceof Error
            ? error.message
            : 'Unexpected connectivity failure.'
        setConnectivity({ state: 'error', message })
      })
      .finally(() => {
        window.clearTimeout(timeout)
        controller.abort()
      })

    return () => {
      active = false
      window.clearTimeout(timeout)
      controller.abort()
    }
  }, [])

  return (
    <main>
      <header className="page-header">
        <p className="badge">{showPilot ? 'Framework pilot' : 'Synthetic demo'}</p>
        <h1>Network Test Automation Web Platform</h1>
      </header>
      {connectivity.state === 'connected' && (
        <>
          <nav aria-label="Execution mode" className="app-mode">
            <button type="button" onClick={() => setShowPilot(!showPilot)}>
              {showPilot ? 'Switch to synthetic demo' : 'Switch to framework pilot'}
            </button>
          </nav>
          {showPilot ? <Pilot /> : <Demo />}
        </>
      )}
      <section className="connectivity" aria-labelledby="backend-heading">
        <h2 id="backend-heading">Backend connectivity</h2>
        {connectivity.state === 'checking' && <p role="status">Checking backend connectivity...</p>}
        {connectivity.state === 'connected' && (
          <>
            <p role="status">Backend connected</p>
            <p>Platform version: {connectivity.version.platform_version}</p>
            <p>Worker contract {connectivity.version.worker_contract_version}: unverified candidate.</p>
          </>
        )}
        {connectivity.state === 'error' && (
          <div role="alert">
            <p>Backend unavailable: {connectivity.message}</p>
            <p>Check that the local API and development proxy are running, then reload this page.</p>
          </div>
        )}
      </section>
      {!showPilot && <p className="scope">Local development · Demo runs are stored in memory.</p>}
    </main>
  )
}

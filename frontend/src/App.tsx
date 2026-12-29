import { useEffect, useState } from 'react'
import { checkBackend } from './api'
import type { PlatformVersion } from './api'
import './styles.css'

type Connectivity =
  | { state: 'checking' }
  | { state: 'connected'; version: PlatformVersion }
  | { state: 'error'; message: string }

export default function App() {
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
      <p className="badge">Foundation stage</p>
      <h1>Network Test Automation Web Platform</h1>
      <p>
        An internal platform for network test execution and results. Execution, scheduling,
        authentication, and artifact access are not implemented yet.
      </p>
      <section aria-labelledby="backend-heading">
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
        <p>Connectivity checks process liveness only, not database, worker, or lab readiness.</p>
      </section>
      <p className="warning">Development scaffold only. Production authentication is not implemented.</p>
    </main>
  )
}

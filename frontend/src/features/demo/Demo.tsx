import { useEffect, useState } from 'react'
import { describeError } from '../../http'
import { getDemoRun, listDemoTestcases, startDemoRun } from './api'
import type { DemoRun, DemoTestcase } from './api'
import ResultArchive from './ResultArchive'
import './demo.css'

const statusLabels = {
  queued: 'Queued',
  running: 'Running',
  completed: 'Completed',
  failed: 'Execution failed',
}

const verdictLabels = {
  passed: 'Passed',
  failed: 'Failed',
  errored: 'Errored',
}

const archiveLabels = {
  pending: 'Pending',
  ready: 'Ready',
  unavailable: 'Unavailable',
}

function isPending(run: DemoRun): boolean {
  return run.status === 'queued' || run.status === 'running' || run.archive_status === 'pending'
}

export default function Demo() {
  const [testcases, setTestcases] = useState<DemoTestcase[] | null>(null)
  const [selectedId, setSelectedId] = useState('')
  const [run, setRun] = useState<DemoRun | null>(null)
  const [starting, setStarting] = useState(false)
  const [error, setError] = useState('')
  const [statusError, setStatusError] = useState('')
  const [retry, setRetry] = useState(0)
  const selected = testcases?.find((testcase) => testcase.id === selectedId)
  const runId = run?.id
  const pending = run !== null && isPending(run)

  useEffect(() => {
    const controller = new AbortController()
    const signal = AbortSignal.any([controller.signal, AbortSignal.timeout(5_000)])
    listDemoTestcases(signal).then(
      (items) => { if (!controller.signal.aborted) setTestcases(items) },
      (failure: unknown) => { if (!controller.signal.aborted) setError(describeError(failure)) },
    )
    return () => controller.abort()
  }, [])

  useEffect(() => {
    if (!runId || !pending) return
    const controller = new AbortController()
    let timer: number | undefined

    function poll(id: string) {
      const signal = AbortSignal.any([controller.signal, AbortSignal.timeout(5_000)])
      getDemoRun(id, signal).then(
        (next) => {
          if (controller.signal.aborted) return
          setRun(next)
          if (isPending(next)) {
            timer = window.setTimeout(() => poll(id), 400)
          }
        },
        (failure: unknown) => {
          if (!controller.signal.aborted) setStatusError(describeError(failure))
        },
      )
    }

    poll(runId)
    return () => {
      controller.abort()
      window.clearTimeout(timer)
    }
  }, [runId, pending, retry])

  async function start() {
    if (!selected || starting || pending) return
    setStarting(true)
    setError('')
    setStatusError('')
    setRun(null)
    try {
      setRun(await startDemoRun(selected.id, AbortSignal.timeout(5_000)))
    } catch (failure) {
      setError(describeError(failure))
    } finally {
      setStarting(false)
    }
  }

  return (
    <section className="demo" aria-labelledby="demo-heading">
      <h2 id="demo-heading">Run a testcase</h2>
      <p className="section-description">This demo uses a synthetic routing table. It makes no lab connections.</p>
      <form className="case-form" onSubmit={(event) => {
        event.preventDefault()
        void start()
      }}>
        <div className="field">
          <label htmlFor="demo-testcase">Testcase</label>
          <select
            id="demo-testcase"
            value={selectedId}
            onChange={(event) => setSelectedId(event.target.value)}
            disabled={!testcases?.length || starting || pending}
            aria-describedby={selected ? 'case-description' : undefined}
          >
            <option value="">{testcases || error ? 'Select a testcase' : 'Loading testcases…'}</option>
            {testcases?.map((testcase) => <option key={testcase.id} value={testcase.id}>{testcase.name}</option>)}
          </select>
        </div>
        <button type="submit" disabled={!selected || starting || pending}>
          {starting ? 'Starting…' : 'Start run'}
        </button>
      </form>
      {selected && <p id="case-description" className="case-description">{selected.description}</p>}
      {error && <p role="alert">{error}</p>}
      {run && (
        <div className="run">
          <div className="run-heading">
            <h3>Run status</h3>
            <p role="status" className="run-status" data-status={run.status}>{statusLabels[run.status]}</p>
          </div>
          <p className="run-id">{run.id}</p>
          <dl className="run-details" aria-live="polite">
            <div>
              <dt>Testcase result</dt>
              <dd>{run.verdict ? verdictLabels[run.verdict] : 'Pending'}</dd>
            </div>
            <div>
              <dt>Result archive</dt>
              <dd>{archiveLabels[run.archive_status]}</dd>
            </div>
          </dl>
          {statusError && (
            <div className="status-error">
              <p role="alert">{statusError}</p>
              <button type="button" className="secondary" onClick={() => {
                setStatusError('')
                setRetry(retry + 1)
              }}>Retry status check</button>
            </div>
          )}
          {run.archive_status === 'ready' && <ResultArchive key={run.id} runId={run.id} />}
        </div>
      )}
    </section>
  )
}

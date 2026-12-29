import { useEffect, useState } from 'react'
import { demoArchiveUrl, getDemoReport } from './api'
import { describeError } from '../../http'

export default function ResultArchive({ runId }: { runId: string }) {
  const [preview, setPreview] = useState<{ report: string } | { error: string } | null>(null)
  const [open, setOpen] = useState(false)

  useEffect(() => {
    if (!open || preview !== null) return
    const controller = new AbortController()
    const signal = AbortSignal.any([controller.signal, AbortSignal.timeout(5_000)])
    getDemoReport(runId, signal).then(
      (report) => { if (!controller.signal.aborted) setPreview({ report }) },
      (error: unknown) => {
        if (!controller.signal.aborted) setPreview({ error: describeError(error) })
      },
    )
    return () => controller.abort()
  }, [open, preview, runId])

  return (
    <div className="archive">
      <div className="actions">
        <button type="button" className="secondary" aria-expanded={open} onClick={() => {
          if (!open && preview && 'error' in preview) setPreview(null)
          setOpen(!open)
        }}>
          {open ? 'Close archive preview' : 'Open result archive'}
        </button>
        <a className="download" href={demoArchiveUrl(runId)}>Download ZIP</a>
      </div>
      {open && (
        <div className="archive-preview">
          {preview === null && <p role="status">Opening archive…</p>}
          {preview && 'error' in preview && <p role="alert">{preview.error}</p>}
          {preview && 'report' in preview && (
            <>
              <h3>report.txt</h3>
              <pre>{preview.report}</pre>
            </>
          )}
        </div>
      )}
    </div>
  )
}

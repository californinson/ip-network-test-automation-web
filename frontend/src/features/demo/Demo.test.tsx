import { fireEvent, render, screen } from '@testing-library/react'
import { expect, it, vi } from 'vitest'
import Demo from './Demo'
import type { DemoRun } from './api'

function mockRun(snapshots: Pick<DemoRun, 'status' | 'verdict' | 'archive_status'>[]) {
  const identity = { id: 'demo-run', testcase_id: 'synthetic-route-lookup' }
  const archivePath = '/api/demo/runs/demo-run/archive'
  const fetchMock = vi.fn(async (path: string) => {
    switch (path) {
      case '/api/demo/testcases':
        return Response.json([
          { id: identity.testcase_id, name: 'Route lookup', description: 'Check the synthetic table.' },
        ])
      case '/api/demo/runs':
        return Response.json(
          { ...identity, status: 'queued', verdict: null, archive_status: 'pending' },
          { status: 202 },
        )
      case '/api/demo/runs/demo-run': {
        const snapshot = snapshots.shift()
        if (!snapshot) throw new Error('Unexpected extra status poll')
        return Response.json({ ...identity, ...snapshot })
      }
      case `${archivePath}/report`:
        return new Response('Synthetic report from the ZIP.')
      default:
        throw new Error(`Unexpected request: ${path}`)
    }
  })
  vi.stubGlobal('fetch', fetchMock)
  return { identity, archivePath, fetchMock }
}

async function startRun() {
  render(<Demo />)
  const start = screen.getByRole('button', { name: 'Start run' })
  expect(start).toBeDisabled()
  await screen.findByRole('option', { name: 'Route lookup' })
  fireEvent.change(screen.getByLabelText('Testcase'), { target: { value: 'synthetic-route-lookup' } })
  fireEvent.click(start)
  return start
}

it.each([
  { status: 'completed', verdict: 'passed', resultLabel: 'Passed' },
  { status: 'completed', verdict: 'failed', resultLabel: 'Failed' },
  { status: 'failed', verdict: 'errored', resultLabel: 'Errored' },
] as const)('opens results for a $verdict testcase once its archive is ready', async ({
  status, verdict, resultLabel,
}) => {
  const { identity, archivePath, fetchMock } = mockRun([
    { status: 'running', verdict: null, archive_status: 'pending' },
    { status, verdict, archive_status: 'pending' },
    { status, verdict, archive_status: 'ready' },
  ])
  const start = await startRun()

  expect(await screen.findByText('Running')).toBeInTheDocument()
  expect(await screen.findByText(resultLabel)).toBeInTheDocument()
  expect(screen.getByText('Pending')).toBeInTheDocument()
  expect(start).toBeDisabled()
  expect(screen.queryByRole('button', { name: 'Open results' })).not.toBeInTheDocument()
  expect(fetchMock).toHaveBeenCalledWith('/api/demo/runs', expect.objectContaining({
    method: 'POST',
    body: JSON.stringify({ testcase_id: identity.testcase_id }),
  }))

  fireEvent.click(await screen.findByRole('button', { name: 'Open results' }))
  expect(await screen.findByText('Synthetic report from the ZIP.')).toBeInTheDocument()
  expect(screen.getByRole('link', { name: 'Download ZIP' })).toHaveAttribute('href', archivePath)
})

it('shows a completed testcase verdict when its archive is unavailable', async () => {
  mockRun([{ status: 'completed', verdict: 'passed', archive_status: 'unavailable' }])
  const start = await startRun()
  expect(await screen.findByText('Unavailable')).toBeInTheDocument()
  expect(screen.getByText('Passed')).toBeInTheDocument()
  expect(screen.queryByRole('button', { name: 'Open results' })).not.toBeInTheDocument()
  expect(screen.queryByRole('link', { name: 'Download ZIP' })).not.toBeInTheDocument()
  expect(start).toBeEnabled()
})

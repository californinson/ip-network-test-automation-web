import { fireEvent, render, screen } from '@testing-library/react'
import { expect, it, vi } from 'vitest'
import Demo from './Demo'

it('selects a testcase, follows server status, and opens the generated report', async () => {
  const run = { id: 'demo-run', testcase_id: 'synthetic-route-lookup' }
  const archivePath = '/api/demo/runs/demo-run/archive'
  let statusRequests = 0
  const fetchMock = vi.fn(async (path: string) => {
    switch (path) {
      case '/api/demo/testcases':
        return Response.json([
          { id: run.testcase_id, name: 'Route lookup', description: 'Check the synthetic table.' },
        ])
      case '/api/demo/runs':
        return Response.json({ ...run, status: 'queued' }, { status: 202 })
      case '/api/demo/runs/demo-run':
        statusRequests++
        return Response.json({ ...run, status: statusRequests === 1 ? 'running' : 'completed' })
      case `${archivePath}/report`:
        return new Response('3 of 3 checks passed.')
      default:
        throw new Error(`Unexpected request: ${path}`)
    }
  })
  vi.stubGlobal('fetch', fetchMock)
  render(<Demo />)
  const start = screen.getByRole('button', { name: 'Start run' })
  expect(start).toBeDisabled()
  await screen.findByRole('option', { name: 'Route lookup' })
  fireEvent.change(screen.getByLabelText('Testcase'), { target: { value: run.testcase_id } })
  fireEvent.click(start)

  expect(await screen.findByText('Running')).toBeInTheDocument()
  expect(start).toBeDisabled()
  expect(screen.queryByRole('button', { name: 'Open result archive' })).not.toBeInTheDocument()
  expect(await screen.findByText('Completed')).toBeInTheDocument()
  expect(fetchMock).toHaveBeenCalledWith('/api/demo/runs', expect.objectContaining({
    method: 'POST',
    body: JSON.stringify({ testcase_id: run.testcase_id }),
  }))

  fireEvent.click(screen.getByRole('button', { name: 'Open result archive' }))
  expect(await screen.findByText('3 of 3 checks passed.')).toBeInTheDocument()
  expect(screen.getByRole('link', { name: 'Download ZIP' })).toHaveAttribute('href', archivePath)
})

import { act, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import App from './App'

const version = {
  platform_version: '0.1.0',
  stage: 'foundation',
  worker_contract_version: '1.0',
  worker_contract_status: 'candidate',
  worker_integration_verified: false,
}

function mockBackend(health: unknown = { status: 'alive' }, metadata: unknown = version) {
  const fetchMock = vi.fn(async (path: string) => {
    if (path === '/api/health/live') return Response.json(health)
    if (path === '/api/version') return Response.json(metadata)
    if (path === '/api/demo/testcases') return Response.json([])
    throw new Error(`Unexpected request: ${path}`)
  })
  vi.stubGlobal('fetch', fetchMock)
  return fetchMock
}

describe('foundation connectivity', () => {
  it('shows pending state before checking both real API paths', async () => {
    const fetchMock = mockBackend()
    render(<App />)
    expect(screen.getByRole('heading', { level: 1 })).toHaveTextContent(
      'Network Test Automation Web Platform',
    )
    expect(screen.getByText('Synthetic demo')).toBeInTheDocument()
    expect(screen.getByRole('status')).toHaveTextContent('Checking backend connectivity...')
    expect(await screen.findByText('Backend connected')).toBeInTheDocument()
    expect(screen.getByText('Platform version: 0.1.0')).toBeInTheDocument()
    expect(screen.getByText(/unverified candidate/)).toBeInTheDocument()
    expect(fetchMock).toHaveBeenCalledTimes(3)
    for (const path of ['/api/health/live', '/api/version']) {
      expect(fetchMock).toHaveBeenCalledWith(path, { signal: expect.any(AbortSignal) })
    }
    expect(screen.queryByRole('alert')).not.toBeInTheDocument()
  })

  it('shows a network error, not a connected fallback', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new TypeError('Failed to fetch')))
    render(<App />)
    expect(await screen.findByRole('alert')).toHaveTextContent('Backend unavailable: Failed to fetch')
    expect(screen.queryByText('Backend connected')).not.toBeInTheDocument()
    expect(screen.queryByText(/Platform version:/)).not.toBeInTheDocument()
  })

  it.each(['/api/health/live', '/api/version'])('displays HTTP failure for %s', async (failedPath) => {
    vi.stubGlobal('fetch', vi.fn(async (path: string) =>
      path === failedPath
        ? new Response('Unavailable', { status: 503 })
        : Response.json(path === '/api/health/live' ? { status: 'alive' } : version),
    ))
    render(<App />)
    expect(await screen.findByRole('alert')).toHaveTextContent(`${failedPath} returned HTTP 503`)
    expect(screen.queryByText('Backend connected')).not.toBeInTheDocument()
  })

  it.each([
    [{ status: 'ready' }, version, 'invalid liveness'],
    [{ status: 'alive' }, {}, 'unsupported platform-version'],
    [{ status: 'alive' }, { ...version, worker_integration_verified: true }, 'unsupported platform-version'],
  ])('rejects unexpected API data (%j)', async (health, metadata, message) => {
    mockBackend(health, metadata)
    render(<App />)
    expect(await screen.findByRole('alert')).toHaveTextContent(message)
    expect(screen.queryByText('Backend connected')).not.toBeInTheDocument()
  })

  it('displays malformed JSON as an error', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response('not json')))
    render(<App />)
    expect(await screen.findByRole('alert')).toHaveTextContent('Backend unavailable:')
  })

  it('times out a stalled backend after five seconds', async () => {
    vi.useFakeTimers()
    vi.stubGlobal('fetch', vi.fn((_path: string, { signal }: RequestInit) =>
      new Promise<Response>((_resolve, reject) => {
        signal?.addEventListener('abort', () => reject(new DOMException('Aborted', 'AbortError')))
      }),
    ))
    render(<App />)
    await act(async () => { await vi.advanceTimersByTimeAsync(5_000) })
    expect(screen.getByRole('alert')).toHaveTextContent('did not respond within 5 seconds')
  })

  it('aborts the other request when one endpoint fails', async () => {
    let remainingSignal: AbortSignal | null | undefined
    vi.stubGlobal('fetch', vi.fn((path: string, { signal }: RequestInit) => {
      if (path === '/api/health/live') return Promise.reject(new TypeError('Failed to fetch'))
      remainingSignal = signal
      return new Promise<Response>((_resolve, reject) => {
        signal?.addEventListener('abort', () => reject(new DOMException('Aborted', 'AbortError')))
      })
    }))
    render(<App />)
    expect(await screen.findByRole('alert')).toHaveTextContent('Failed to fetch')
    expect(remainingSignal?.aborted).toBe(true)
  })

  it('aborts pending requests when unmounted', () => {
    const signals: AbortSignal[] = []
    vi.stubGlobal('fetch', vi.fn((_path: string, { signal }: RequestInit) => {
      if (signal) signals.push(signal)
      return new Promise<Response>((_resolve, reject) => {
        signal?.addEventListener('abort', () => reject(new DOMException('Aborted', 'AbortError')))
      })
    }))
    const { unmount } = render(<App />)
    unmount()
    expect(signals).toHaveLength(2)
    expect(signals.every((signal) => signal.aborted)).toBe(true)
  })
})

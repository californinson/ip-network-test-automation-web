import { getJson } from '../../http'

export type DemoTestcase = {
  id: string
  name: string
  description: string
}

export type DemoRun = {
  id: string
  testcase_id: string
  status: 'queued' | 'running' | 'completed' | 'failed'
  verdict: 'passed' | 'failed' | 'errored' | null
  archive_status: 'pending' | 'ready' | 'unavailable'
}

function isTestcase(value: unknown): value is DemoTestcase {
  return typeof value === 'object' && value !== null &&
    'id' in value && typeof value.id === 'string' &&
    'name' in value && typeof value.name === 'string' &&
    'description' in value && typeof value.description === 'string'
}

function isRun(value: unknown): value is DemoRun {
  return typeof value === 'object' && value !== null &&
    'id' in value && typeof value.id === 'string' &&
    'testcase_id' in value && typeof value.testcase_id === 'string' &&
    'status' in value &&
    (value.status === 'queued' || value.status === 'running' ||
      value.status === 'completed' || value.status === 'failed') &&
    'verdict' in value &&
    (value.verdict === null || value.verdict === 'passed' ||
      value.verdict === 'failed' || value.verdict === 'errored') &&
    'archive_status' in value &&
    (value.archive_status === 'pending' || value.archive_status === 'ready' ||
      value.archive_status === 'unavailable')
}

export async function listDemoTestcases(signal: AbortSignal): Promise<DemoTestcase[]> {
  const data = await getJson('/api/demo/testcases', signal)
  if (!Array.isArray(data) || !data.every(isTestcase)) {
    throw new Error('The server returned an invalid testcase list.')
  }
  return data
}

export async function startDemoRun(testcaseId: string, signal: AbortSignal): Promise<DemoRun> {
  const data = await getJson('/api/demo/runs', signal, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ testcase_id: testcaseId }),
  })
  if (!isRun(data) || data.testcase_id !== testcaseId) {
    throw new Error('The server returned an invalid run.')
  }
  return data
}

export async function getDemoRun(id: string, signal: AbortSignal): Promise<DemoRun> {
  const data = await getJson(`/api/demo/runs/${encodeURIComponent(id)}`, signal)
  if (!isRun(data) || data.id !== id) {
    throw new Error('The server returned an invalid run status.')
  }
  return data
}

export function demoArchiveUrl(id: string): string {
  return `/api/demo/runs/${encodeURIComponent(id)}/archive`
}

export async function getDemoReport(id: string, signal: AbortSignal): Promise<string> {
  const response = await fetch(`${demoArchiveUrl(id)}/report`, { signal })
  if (!response.ok) {
    throw new Error(`The archive preview returned HTTP ${response.status}.`)
  }
  return response.text()
}

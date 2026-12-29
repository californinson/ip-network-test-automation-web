export async function getJson(path: string, signal: AbortSignal, request?: RequestInit): Promise<unknown> {
  const response = await fetch(path, { ...request, signal })
  if (!response.ok) {
    throw new Error(`${path} returned HTTP ${response.status}.`)
  }
  return response.json()
}

export function describeError(error: unknown): string {
  return error instanceof Error ? error.message : 'Unexpected demo error.'
}

export type PlatformVersion = {
  platform_version: string
  stage: 'foundation'
  worker_contract_version: '1.0'
  worker_contract_status: 'candidate'
  worker_integration_verified: false
}

async function getJson(path: string, signal: AbortSignal): Promise<unknown> {
  const response = await fetch(path, { signal })
  if (!response.ok) {
    throw new Error(`${path} returned HTTP ${response.status}.`)
  }
  return response.json()
}

function isVersion(value: unknown): value is PlatformVersion {
  return (
    typeof value === 'object' &&
    value !== null &&
    'platform_version' in value &&
    typeof value.platform_version === 'string' &&
    value.platform_version.length > 0 &&
    'stage' in value &&
    value.stage === 'foundation' &&
    'worker_contract_version' in value &&
    value.worker_contract_version === '1.0' &&
    'worker_contract_status' in value &&
    value.worker_contract_status === 'candidate' &&
    'worker_integration_verified' in value &&
    value.worker_integration_verified === false
  )
}

export async function checkBackend(signal: AbortSignal): Promise<PlatformVersion> {
  const [health, version] = await Promise.all([
    getJson('/api/health/live', signal),
    getJson('/api/version', signal),
  ])
  if (
    typeof health !== 'object' ||
    health === null ||
    !('status' in health) ||
    health.status !== 'alive'
  ) {
    throw new Error('The backend returned an invalid liveness response.')
  }
  if (!isVersion(version)) {
    throw new Error('The backend returned an unsupported platform-version response.')
  }
  return version
}

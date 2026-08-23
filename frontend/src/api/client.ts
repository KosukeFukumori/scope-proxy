import { ApiError } from './errors'
import { ADMIN_PATH } from '../config/adminPath'

export { ApiError } from './errors'

// Static string so Vite can dead-code-eliminate whichever branch isn't used per build mode.
const DEMO_MODE = import.meta.env.MODE === 'demo'

// Call sites pass paths relative to the admin mount point (e.g. "/api/tokens"); ADMIN_PATH
// is prepended here so it only needs to be resolved in one place.
async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const url = `${ADMIN_PATH}${path}`
  if (DEMO_MODE) {
    const { mockRequest } = await import('../demo/mockApi')
    return mockRequest<T>(url, init)
  }

  const response = await fetch(url, {
    ...init,
    credentials: 'include',
    headers: {
      'Content-Type': 'application/json',
      ...init?.headers,
    },
  })

  if (!response.ok) {
    const body = await response.json().catch(() => ({ detail: response.statusText }))
    throw new ApiError(response.status, body.detail ?? response.statusText)
  }

  if (response.status === 204) {
    return undefined as T
  }

  return response.json() as Promise<T>
}

export const apiClient = {
  get: <T>(path: string) => request<T>(path),
  post: <T>(path: string, body?: unknown) =>
    request<T>(path, { method: 'POST', body: body === undefined ? undefined : JSON.stringify(body) }),
  put: <T>(path: string, body?: unknown) =>
    request<T>(path, { method: 'PUT', body: body === undefined ? undefined : JSON.stringify(body) }),
  patch: <T>(path: string, body?: unknown) =>
    request<T>(path, { method: 'PATCH', body: body === undefined ? undefined : JSON.stringify(body) }),
  delete: <T>(path: string) => request<T>(path, { method: 'DELETE' }),
}

export class ApiError extends Error { constructor(message: string, public status: number) { super(message) } }
export async function api<T>(path: string, token = '', init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers)
  if (token) headers.set('Authorization', `Bearer ${token}`)
  if (init.body) headers.set('Content-Type', 'application/json')
  let response: Response
  try { response = await fetch(`/api/v1${path}`, { ...init, headers }) }
  catch { throw new ApiError('无法连接后台，请确认后台已启动后重试。', 0) }
  if (!response.ok) {
    let message = `请求失败（${response.status}）`
    try {
      const data = await response.json()
      const detail = data.error?.details?.[0]?.message
      message = detail || data.error?.message || message
    } catch { /* A non-JSON response still gets a clear status. */ }
    throw new ApiError(message, response.status)
  }
  if (response.status === 204) return undefined as T
  return response.json() as Promise<T>
}
export function errorText(error: unknown): string { return error instanceof Error ? error.message : '操作失败，请重试。' }

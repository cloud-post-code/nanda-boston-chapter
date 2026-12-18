/**
 * The only module that talks to the member app API.
 * Relative URLs, session cookie included: in production FastAPI serves this
 * dashboard from the same origin as the API.
 */
import {
  type ActionInput,
  type ActionName,
  type ActionOutput,
  type AgentHub,
  type CreateConnectionInput,
  type CreatedConnection,
  type Session,
  type SignInInput,
  type SignUpInput,
} from './types'

export class ApiError extends Error {
  readonly status: number
  readonly code: string

  constructor(status: number, code: string, message: string) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.code = code
  }
}

type ApiErrorListener = (error: ApiError) => void
const listeners = new Set<ApiErrorListener>()

/** Hear about every failed request. Returns the function that unsubscribes. */
export function onApiError(listener: ApiErrorListener): () => void {
  listeners.add(listener)
  return () => {
    listeners.delete(listener)
  }
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null
}

function validationMessage(items: unknown[]): string {
  const lines = items.filter(isRecord).map((item) => {
    const loc = Array.isArray(item.loc) ? item.loc : []
    const field = loc.length > 0 ? String(loc[loc.length - 1]) : ''
    const msg = typeof item.msg === 'string' ? item.msg : 'is not valid'
    return field ? `${field}: ${msg}` : msg
  })
  return lines.join('. ') || 'Some of the input is not valid.'
}

/** Turn an error response body into an ApiError. */
function toApiError(status: number, body: unknown): ApiError {
  const detail = isRecord(body) ? body.detail : undefined
  if (isRecord(detail) && typeof detail.code === 'string') {
    const message =
      typeof detail.message === 'string' ? detail.message : detail.code
    return new ApiError(status, detail.code, message)
  }
  if (Array.isArray(detail)) {
    return new ApiError(status, 'validation_error', validationMessage(detail))
  }
  if (typeof detail === 'string') {
    return new ApiError(status, 'http_error', detail)
  }
  return new ApiError(
    status,
    'http_error',
    `The server returned an error (${status}).`
  )
}

async function readJson(response: Response): Promise<unknown> {
  const text = await response.text()
  if (!text) return undefined
  try {
    return JSON.parse(text) as unknown
  } catch {
    return undefined
  }
}

function fail(error: ApiError): never {
  listeners.forEach((listener) => listener(error))
  throw error
}

async function request<T>(
  method: 'GET' | 'POST' | 'DELETE',
  path: string,
  body?: unknown
): Promise<T> {
  let response: Response
  try {
    response = await fetch(path, {
      method,
      credentials: 'include',
      headers:
        body === undefined ? undefined : { 'content-type': 'application/json' },
      body: body === undefined ? undefined : JSON.stringify(body),
    })
  } catch {
    return fail(
      new ApiError(
        0,
        'network_error',
        'Could not reach the chapter server. Check your connection and try again.'
      )
    )
  }
  const payload = await readJson(response)
  if (!response.ok) return fail(toApiError(response.status, payload))
  return payload as T
}

export function signUp(input: SignUpInput): Promise<Session> {
  const { invite_code: inviteCode, ...rest } = input
  const body = inviteCode ? { ...rest, invite_code: inviteCode } : rest
  return request('POST', '/api/auth/sign-up', body)
}

export function signIn(input: SignInInput): Promise<Session> {
  return request('POST', '/api/auth/sign-in', input)
}

export function signOut(): Promise<void> {
  return request('POST', '/api/auth/sign-out')
}

export function getMe(): Promise<Session> {
  return request('GET', '/api/auth/me')
}

export function getAgentHub(): Promise<AgentHub> {
  return request('GET', '/api/agent-hub')
}

export function createConnection(
  input: CreateConnectionInput
): Promise<CreatedConnection> {
  return request('POST', '/api/agent-connections', input)
}

export function revokeConnection(id: number): Promise<void> {
  return request('DELETE', `/api/agent-connections/${id}`)
}

/** Call a chapter action. Agents call the same actions over MCP. */
export function callAction<K extends ActionName>(
  name: K,
  input: ActionInput<K>
): Promise<ActionOutput<K>> {
  return request('POST', `/api/actions/${name}`, input)
}

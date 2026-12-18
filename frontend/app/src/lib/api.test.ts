import { afterEach, describe, expect, it, vi } from 'vitest'
import {
  ApiError,
  callAction,
  createConnection,
  getMe,
  onApiError,
  revokeConnection,
  signUp,
} from './api'

function respond(status: number, body?: unknown, statusText = '') {
  const init = {
    status,
    statusText,
    headers: { 'content-type': 'application/json' },
  }
  return new Response(body === undefined ? null : JSON.stringify(body), init)
}

function stubFetch(response: Response | Error) {
  const mock = vi.fn(async (_url: RequestInfo | URL, _init?: RequestInit) => {
    if (response instanceof Error) throw response
    return response.clone()
  })
  vi.stubGlobal('fetch', mock)
  return mock
}

async function capture(promise: Promise<unknown>): Promise<ApiError> {
  try {
    await promise
  } catch (error) {
    if (error instanceof ApiError) return error
    throw error
  }
  throw new Error('expected the call to reject')
}

afterEach(() => {
  vi.unstubAllGlobals()
})

describe('api error mapping', () => {
  it('maps detail.code and detail.message onto ApiError', async () => {
    stubFetch(
      respond(403, {
        detail: { code: 'agent_required', message: 'Connect an agent.' },
      })
    )
    const error = await capture(callAction('list_members', {}))
    expect(error.status).toBe(403)
    expect(error.code).toBe('agent_required')
    expect(error.message).toBe('Connect an agent.')
  })

  it('maps a 401 to not_signed_in', async () => {
    stubFetch(
      respond(401, {
        detail: { code: 'not_signed_in', message: 'Sign in first.' },
      })
    )
    const error = await capture(getMe())
    expect(error.status).toBe(401)
    expect(error.code).toBe('not_signed_in')
  })

  it('turns FastAPI 422 lists into one readable message', async () => {
    stubFetch(
      respond(422, {
        detail: [
          { loc: ['body', 'email'], msg: 'value is not a valid email address' },
          {
            loc: ['body', 'password'],
            msg: 'String should have at least 8 characters',
          },
        ],
      })
    )
    const error = await capture(
      signUp({ name: 'A', email: 'x', password: '1' })
    )
    expect(error.status).toBe(422)
    expect(error.code).toBe('validation_error')
    expect(error.message).toBe(
      'email: value is not a valid email address. ' +
        'password: String should have at least 8 characters'
    )
  })

  it('falls back to http_error when the body is not JSON', async () => {
    stubFetch(new Response('<html>bad gateway</html>', { status: 502 }))
    const error = await capture(getMe())
    expect(error.status).toBe(502)
    expect(error.code).toBe('http_error')
    expect(error.message).toBe('The server returned an error (502).')
  })

  it('maps a network failure to status 0 and network_error', async () => {
    stubFetch(new TypeError('Failed to fetch'))
    const error = await capture(getMe())
    expect(error.status).toBe(0)
    expect(error.code).toBe('network_error')
  })

  it('notifies onApiError listeners and lets them unsubscribe', async () => {
    stubFetch(
      respond(401, {
        detail: { code: 'not_signed_in', message: 'Sign in first.' },
      })
    )
    const seen: string[] = []
    const off = onApiError((error) => seen.push(error.code))
    await capture(getMe())
    off()
    await capture(getMe())
    expect(seen).toEqual(['not_signed_in'])
  })
})

describe('api requests', () => {
  it('posts actions to a relative URL with credentials and a JSON body', async () => {
    const mock = stubFetch(respond(200, { total: 0, members: [] }))
    const result = await callAction('list_members', { query: 'dana' })
    expect(result).toEqual({ total: 0, members: [] })
    const [url, init] = mock.mock.calls[0]
    expect(url).toBe('/api/actions/list_members')
    expect(init?.method).toBe('POST')
    expect(init?.credentials).toBe('include')
    expect(init?.body).toBe(JSON.stringify({ query: 'dana' }))
  })

  it('sends invite_code only when there is one', async () => {
    const mock = stubFetch(respond(201, { member: {}, agent_ready: false }))
    await signUp({ name: 'A', email: 'a@b.org', password: 'long-enough' })
    await signUp({
      name: 'A',
      email: 'a@b.org',
      password: 'long-enough',
      invite_code: 'abc',
    })
    expect(JSON.parse(String(mock.mock.calls[0][1]?.body))).not.toHaveProperty(
      'invite_code'
    )
    expect(JSON.parse(String(mock.mock.calls[1][1]?.body)).invite_code).toBe(
      'abc'
    )
  })

  it('resolves 204 responses without parsing a body', async () => {
    const mock = stubFetch(new Response(null, { status: 204 }))
    await expect(revokeConnection(7)).resolves.toBeUndefined()
    expect(mock.mock.calls[0][0]).toBe('/api/agent-connections/7')
    expect(mock.mock.calls[0][1]?.method).toBe('DELETE')
  })

  it('creates a connection with label and platform', async () => {
    const mock = stubFetch(respond(201, { token: 't' }))
    await createConnection({ label: 'Claude', platform: 'claude' })
    expect(mock.mock.calls[0][0]).toBe('/api/agent-connections')
    expect(mock.mock.calls[0][1]?.body).toBe(
      JSON.stringify({ label: 'Claude', platform: 'claude' })
    )
  })
})

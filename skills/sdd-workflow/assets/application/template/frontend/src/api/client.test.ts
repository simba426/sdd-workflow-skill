import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { AxiosError, AxiosHeaders } from 'axios'
import { api, ApiError } from './client'

const notify = vi.hoisted(() => vi.fn())
vi.mock('../composables/useToast', () => ({ useToast: () => ({ error: notify }) }))

describe('API boundary', () => {
  beforeEach(() => {
    notify.mockClear()
    vi.spyOn(console, 'error').mockImplementation(() => {})
  })
  afterEach(() => vi.restoreAllMocks())

  it('passes successful data and attaches a request ID', async () => {
    api.defaults.adapter = async config => {
      expect(config.headers.get('X-Request-ID')).toMatch(/^[\w-]+$/)
      return { data: { code: 20000, data: { status: 'ok' } }, status: 200, statusText: 'OK', headers: {}, config }
    }
    expect((await api.get('/health')).data.data.status).toBe('ok')
    expect(notify).not.toHaveBeenCalled()
  })

  it('rejects business failure and notifies once', async () => {
    api.defaults.adapter = async config => ({ data: { code: 40403, message: 'Missing', requestId: 'req-1' }, status: 200, statusText: 'OK', headers: {}, config })
    await expect(api.get('/items')).rejects.toMatchObject({ code: 40403, requestId: 'req-1' })
    expect(notify).toHaveBeenCalledTimes(1)
  })

  it('rejects HTTP failure and keeps its code', async () => {
    api.defaults.adapter = async config => {
      throw new AxiosError('HTTP error', 'ERR_BAD_RESPONSE', config, undefined, {
        data: { code: 50001, message: 'Internal service error', requestId: 'req-2' },
        status: 500, statusText: 'Error', headers: new AxiosHeaders(), config
      })
    }
    await expect(api.get('/items')).rejects.toMatchObject({ code: 50001, requestId: 'req-2' })
    expect(notify).toHaveBeenCalledTimes(1)
  })

  it('rejects transport failure without pretending success', async () => {
    api.defaults.adapter = async config => { throw new AxiosError('Network error', 'ERR_NETWORK', config) }
    const request = api.get('/health')
    await expect(request).rejects.toBeInstanceOf(ApiError)
    await expect(request).rejects.toHaveProperty('cause.code', 'ERR_NETWORK')
    expect(notify).toHaveBeenCalledTimes(1)
  })
})

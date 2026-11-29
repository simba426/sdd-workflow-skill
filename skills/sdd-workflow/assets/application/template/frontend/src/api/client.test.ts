import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { AxiosError, AxiosHeaders } from 'axios'
import { api, ApiError } from './client'

const notify = vi.hoisted(() => vi.fn())
vi.mock('../composables/useToast', () => ({ useToast: () => ({ error: notify }) }))

function httpFailure(status: number, data: unknown, requestId: string) {
  return async (config: any) => {
    throw new AxiosError('HTTP error', 'ERR_BAD_RESPONSE', config, undefined, {
      data, status, statusText: 'Error', headers: new AxiosHeaders({ 'x-request-id': requestId }), config
    })
  }
}

describe('API boundary', () => {
  beforeEach(() => {
    notify.mockClear()
    vi.spyOn(console, 'error').mockImplementation(() => {})
  })
  afterEach(() => {
    vi.restoreAllMocks()
    vi.unstubAllGlobals()
  })

  it('passes successful data and attaches a request ID', async () => {
    api.defaults.adapter = async config => {
      expect(config.headers.get('X-Request-ID')).toMatch(/^[\w-]+$/)
      return { data: { status: 'ok' }, status: 200, statusText: 'OK', headers: {}, config }
    }
    expect((await api.get('/health')).data.status).toBe('ok')
    expect(notify).not.toHaveBeenCalled()
  })

  it('shows the problem detail of an expected rejection once and keeps its code', async () => {
    api.defaults.adapter = httpFailure(404, { title: 'Resource not found', status: 404, detail: '项目不存在', code: 'not_found' }, 'req-1')
    await expect(api.get('/items/7')).rejects.toMatchObject({ status: 404, code: 'not_found', requestId: 'req-1', message: '项目不存在' })
    expect(notify).toHaveBeenCalledExactlyOnceWith('项目不存在')
  })

  it.each([['zh-CN', '服务暂时不可用，请稍后重试'], ['en-US', 'Service unavailable. Please try again later.']])(
    'uses a localized message for internal failures in %s',
    async (lang, message) => {
      vi.stubGlobal('document', { documentElement: { lang } })
      api.defaults.adapter = httpFailure(500, { title: 'Internal server error', status: 500, code: 'internal_error' }, 'req-2')
      await expect(api.get('/items')).rejects.toMatchObject({ status: 500, code: 'internal_error', requestId: 'req-2', message })
      expect(notify).toHaveBeenCalledExactlyOnceWith(message)
    }
  )

  it('rejects transport failure without pretending success', async () => {
    api.defaults.adapter = async config => { throw new AxiosError('Network error', 'ERR_NETWORK', config) }
    const request = api.get('/health')
    await expect(request).rejects.toBeInstanceOf(ApiError)
    await expect(request).rejects.toHaveProperty('cause.code', 'ERR_NETWORK')
    expect(notify).toHaveBeenCalledTimes(1)
  })
})

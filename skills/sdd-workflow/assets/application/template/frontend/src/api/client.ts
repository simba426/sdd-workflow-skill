import axios from 'axios'
import { useToast } from '../composables/useToast'

/** RFC 9457 Problem Details returned by the API for every failure. */
export interface Problem {
  type?: string
  title?: string
  status?: number
  detail?: string
  instance?: string
  code?: string
  requestId?: string
  errors?: { loc: (string | number)[], msg: string, type: string }[]
}

export interface Page<T> {
  items: T[]
  total: number
  page: number
  pageSize: number
  totalPages: number
}

export class ApiError extends Error {
  constructor(message: string, readonly status?: number, readonly code?: string, readonly requestId?: string, cause?: unknown) {
    super(message, { cause })
    this.name = 'ApiError'
  }
}

export const api = axios.create({ baseURL: import.meta.env.VITE_API_BASE_URL || '/api', timeout: 15000 })
api.interceptors.request.use(config => {
  config.headers.set('X-Request-ID', crypto.randomUUID())
  return config
})

const FALLBACKS: Record<number, [string, string]> = {
  401: ['请先登录', 'Authentication required'],
  403: ['无权执行此操作', 'Access denied'],
  404: ['记录不存在', 'Resource not found'],
  409: ['数据状态已变化，请刷新后重试', 'The resource changed. Refresh and try again.'],
  422: ['请求参数无效', 'Invalid request parameters']
}

function localized([chinese, english]: [string, string]) {
  const isChinese = (globalThis.document?.documentElement.lang || 'zh-CN').toLowerCase().startsWith('zh')
  return isChinese ? chinese : english
}

function fallbackFor(status: number) {
  if (FALLBACKS[status]) return localized(FALLBACKS[status])
  return localized(status >= 500 ? ['服务暂时不可用，请稍后重试', 'Service unavailable. Please try again later.']
    : ['服务请求失败', 'Server request failed'])
}

function report(error: ApiError): never {
  console.error('API request failed', { status: error.status, code: error.code, requestId: error.requestId }, error.stack,
    error.cause instanceof Error ? error.cause.stack : undefined)
  useToast().error(error.message)
  throw error
}

api.interceptors.response.use(response => response, (error: unknown) => {
  if (axios.isAxiosError<Problem>(error)) {
    const response = error.response
    const requestId = response?.headers['x-request-id'] || error.config?.headers.get('X-Request-ID')?.toString()
    if (!response) {
      return report(new ApiError(localized(['网络连接失败，请重试', 'Network connection failed. Please try again.']),
        undefined, undefined, requestId, error))
    }
    const problem = typeof response.data === 'object' && response.data ? response.data : {}
    // `detail` is written for the end user; the generic `title` is not localized.
    const message = response.status < 500 && problem.detail ? problem.detail : fallbackFor(response.status)
    return report(new ApiError(message, response.status, problem.code, requestId, error))
  }
  return report(new ApiError(localized(['请求失败，请重试', 'Request failed. Please try again.']), undefined, undefined, undefined, error))
})

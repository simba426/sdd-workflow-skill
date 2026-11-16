import axios from 'axios'
import { useToast } from '../composables/useToast'

export interface ApiResult<T> {
  code: number
  message: string
  data: T | null
  requestId: string | null
}

export interface Page<T> {
  pageNum: number
  pageSize: number
  total: number
  totalPage: number
  list: T[]
}

export class ApiError extends Error {
  code?: number
  requestId?: string
  constructor(message: string, code?: number, requestId?: string, cause?: unknown) {
    super(message, { cause })
    this.name = 'ApiError'
    this.code = code
    this.requestId = requestId
  }
}

export const api = axios.create({ baseURL: import.meta.env.VITE_API_BASE_URL || '/api', timeout: 15000 })
api.interceptors.request.use(config => {
  config.headers.set('X-Request-ID', crypto.randomUUID())
  return config
})

function report(error: ApiError): never {
  console.error('API request failed', { code: error.code, requestId: error.requestId }, error.stack,
    error.cause instanceof Error ? error.cause.stack : undefined)
  useToast().error(error.message)
  throw error
}

api.interceptors.response.use(response => {
  const body = response.data as ApiResult<unknown>
  if (!body || typeof body.code !== 'number') {
    return report(new ApiError('服务返回了无法识别的响应'))
  }
  if (body.code !== 20000) {
    return report(new ApiError(body.message || '操作失败', body.code, body.requestId || undefined))
  }
  return response
}, (error: unknown) => {
  if (axios.isAxiosError(error)) {
    const body = error.response?.data as Partial<ApiResult<unknown>> | undefined
    return report(new ApiError(
      body?.message || (error.response ? '服务请求失败' : '网络连接失败，请重试'),
      body?.code, body?.requestId || error.response?.headers['x-request-id'], error
    ))
  }
  return report(new ApiError('请求失败，请重试', undefined, undefined, error))
})

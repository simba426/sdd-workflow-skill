import { ElMessage } from 'element-plus'

export function useToast() {
  return {
    success: (message: string) => ElMessage({ message, type: 'success', grouping: true }),
    error: (message: string) => ElMessage({ message, type: 'error', grouping: true })
  }
}

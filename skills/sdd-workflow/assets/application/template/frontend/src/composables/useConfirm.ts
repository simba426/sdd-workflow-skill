import { ElMessageBox } from 'element-plus'

export async function useConfirm(message: string): Promise<boolean> {
  try {
    await ElMessageBox.confirm(message, '确认操作', {
      confirmButtonText: '确认', cancelButtonText: '取消', type: 'warning',
      distinguishCancelAndClose: true
    })
    return true
  } catch (reason) {
    if (reason === 'cancel' || reason === 'close') return false
    throw reason
  }
}

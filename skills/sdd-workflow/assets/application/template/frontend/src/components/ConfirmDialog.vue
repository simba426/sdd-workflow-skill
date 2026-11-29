<script setup lang="ts">
const open = defineModel<boolean>('open', { default: false })

const {
  title = '确认操作',
  message,
  confirmLabel = '确认执行',
  cancelLabel = '取消',
  tone = 'warning'
} = defineProps<{
  title?: string
  message: string
  confirmLabel?: string
  cancelLabel?: string
  tone?: 'warning' | 'danger'
}>()

const emit = defineEmits<{
  confirm: []
}>()

function handleConfirm() {
  open.value = false
  emit('confirm')
}
</script>

<template>
  <el-dialog v-model="open" :title="title" width="min(440px, 92vw)" align-center>
    <p class="ds-confirm-message">{{ message }}</p>
    <template #footer>
      <div class="ds-confirm-footer">
        <button type="button" class="ds-btn" @click="open = false">{{ cancelLabel }}</button>
        <button
          type="button"
          :class="['ds-btn', tone === 'danger' ? 'ds-btn-danger' : 'ds-btn-primary']"
          @click="handleConfirm"
        >
          {{ confirmLabel }}
        </button>
      </div>
    </template>
  </el-dialog>
</template>

<style scoped>
.ds-confirm-message {
  margin: 0;
  color: var(--ds-text-secondary);
  line-height: 1.6;
}

.ds-confirm-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}
</style>

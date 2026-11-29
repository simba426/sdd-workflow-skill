<script setup lang="ts">
const open = defineModel<boolean>('open', { default: false })

const { title, description, confirmLabel = '保存变更', cancelLabel = '取消', submitting = false } = defineProps<{
  title: string
  description?: string
  confirmLabel?: string
  cancelLabel?: string
  submitting?: boolean
}>()

const emit = defineEmits<{
  submit: []
}>()
</script>

<template>
  <el-drawer v-model="open" direction="rtl" size="min(520px, 94vw)" :title="title">
    <div class="ds-drawer-body">
      <p v-if="description" class="ds-drawer-description">{{ description }}</p>
      <slot />
    </div>
    <template #footer>
      <div class="ds-drawer-footer">
        <button type="button" class="ds-btn" :disabled="submitting" @click="open = false">
          {{ cancelLabel }}
        </button>
        <button type="button" class="ds-btn ds-btn-primary" :disabled="submitting" @click="emit('submit')">
          {{ confirmLabel }}
        </button>
      </div>
    </template>
  </el-drawer>
</template>

<style scoped>
.ds-drawer-body {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.ds-drawer-description {
  margin: 0;
  color: var(--ds-text-muted);
  font-size: var(--ds-font-size-sm);
}

.ds-drawer-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  padding-top: 12px;
  border-top: 1px solid var(--ds-border-default);
}
</style>

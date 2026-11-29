<script setup lang="ts">
import UiIcon from './UiIcon.vue'

const { title, description, code, requestId, retryLabel = '重新加载' } = defineProps<{
  title: string
  description: string
  code?: string
  requestId?: string
  retryLabel?: string
}>()

const emit = defineEmits<{
  retry: []
}>()
</script>

<template>
  <section class="ds-error-state" role="alert">
    <div class="ds-error-badge">
      <UiIcon name="danger" :size="20" />
    </div>
    <div class="ds-error-body">
      <h3 class="ds-error-title">{{ title }}</h3>
      <p class="ds-error-description">{{ description }}</p>
      <p v-if="code || requestId" class="ds-error-meta ds-mono">
        <span v-if="code">code={{ code }}</span>
        <span v-if="requestId">requestId={{ requestId }}</span>
      </p>
      <div class="ds-error-actions">
        <button type="button" class="ds-btn" @click="emit('retry')">
          <UiIcon name="refresh" :size="15" />
          <span>{{ retryLabel }}</span>
        </button>
        <slot name="extra" />
      </div>
    </div>
  </section>
</template>

<style scoped>
.ds-error-state {
  padding: 24px;
  border-radius: var(--ds-radius-md);
  border: 1px solid var(--ds-border-default);
  border-left: 4px solid var(--ds-danger);
  background: var(--ds-bg-surface);
  display: flex;
  align-items: flex-start;
  gap: 14px;
}

.ds-error-badge {
  width: 36px;
  height: 36px;
  border-radius: var(--ds-radius-sm);
  background: var(--ds-danger-soft);
  color: var(--ds-danger-text);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.ds-error-body {
  display: flex;
  flex-direction: column;
  gap: 6px;
  min-width: 0;
}

.ds-error-title {
  margin: 0;
  font-size: var(--ds-font-size-h2);
  font-weight: 600;
}

.ds-error-description {
  margin: 0;
  color: var(--ds-text-secondary);
  max-width: 62ch;
}

.ds-error-meta {
  margin: 2px 0 0;
  display: flex;
  gap: 14px;
  flex-wrap: wrap;
  font-size: var(--ds-font-size-sm);
  color: var(--ds-text-muted);
}

.ds-error-actions {
  margin-top: 8px;
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}
</style>

<script setup lang="ts">
import { computed } from 'vue'

export type StatusTone = 'success' | 'warning' | 'danger' | 'info' | 'neutral'

const { label, tone = 'neutral' } = defineProps<{
  label: string
  tone?: StatusTone
}>()

const tagClasses = computed(() => ['ds-status-tag', `ds-status-${tone}`])
</script>

<template>
  <span :class="tagClasses">
    <span class="ds-status-marker" aria-hidden="true" />
    <span class="ds-status-label">{{ label }}</span>
  </span>
</template>

<style scoped>
.ds-status-tag {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 2px 9px;
  border-radius: var(--ds-radius-pill);
  font-size: var(--ds-font-size-sm);
  font-weight: 500;
  line-height: 1.45;
  white-space: nowrap;
  border: 1px solid transparent;
}

.ds-status-marker {
  width: 6px;
  height: 6px;
  border-radius: 999px;
  background: currentColor;
}

.ds-status-success {
  background: var(--ds-success-soft);
  color: var(--ds-success-text);
}

.ds-status-warning {
  background: var(--ds-warning-soft);
  color: var(--ds-warning-text);
  border-style: dashed;
  border-color: currentColor;
}

.ds-status-danger {
  background: var(--ds-danger-soft);
  color: var(--ds-danger-text);
}

.ds-status-danger .ds-status-marker {
  border-radius: 1px;
  transform: rotate(45deg);
}

.ds-status-info {
  background: var(--ds-info-soft);
  color: var(--ds-info-text);
}

.ds-status-neutral {
  background: var(--ds-bg-subtle);
  color: var(--ds-text-secondary);
  border-color: var(--ds-border-default);
}
</style>

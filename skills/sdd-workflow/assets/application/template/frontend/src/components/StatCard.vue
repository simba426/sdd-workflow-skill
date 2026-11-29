<script setup lang="ts">
import { computed } from 'vue'

const { label, value, delta, trend = 'neutral', hint } = defineProps<{
  label: string
  value: string | number
  delta?: string
  trend?: 'up' | 'down' | 'neutral'
  hint?: string
}>()

const deltaClasses = computed(() => ['ds-stat-delta', `ds-stat-delta-${trend}`])
</script>

<template>
  <article class="ds-stat-card">
    <div class="ds-stat-top">
      <span class="ds-stat-label">{{ label }}</span>
      <span v-if="delta" :class="deltaClasses">{{ delta }}</span>
    </div>
    <div class="ds-stat-value ds-tabular">{{ value }}</div>
    <p v-if="hint" class="ds-stat-hint">{{ hint }}</p>
  </article>
</template>

<style scoped>
.ds-stat-card {
  background: var(--ds-bg-surface);
  border: 1px solid var(--ds-border-default);
  border-radius: var(--ds-radius-md);
  padding: var(--ds-panel-padding);
  box-shadow: var(--ds-shadow-sm);
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.ds-stat-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.ds-stat-label {
  color: var(--ds-text-muted);
  font-size: var(--ds-font-size-sm);
  font-weight: 500;
}

.ds-stat-value {
  font-size: var(--ds-font-size-kpi);
  font-weight: 650;
  letter-spacing: var(--ds-heading-tracking);
  line-height: 1.2;
  color: var(--ds-text-primary);
}

.ds-stat-delta {
  font-size: var(--ds-font-size-sm);
  font-weight: 500;
  padding: 1px 7px;
  border-radius: var(--ds-radius-pill);
}

.ds-stat-delta-up {
  background: var(--ds-success-soft);
  color: var(--ds-success-text);
}

.ds-stat-delta-down {
  background: var(--ds-warning-soft);
  color: var(--ds-warning-text);
}

.ds-stat-delta-neutral {
  background: var(--ds-bg-subtle);
  color: var(--ds-text-secondary);
}

.ds-stat-hint {
  margin: 0;
  font-size: var(--ds-font-size-sm);
  color: var(--ds-text-muted);
}
</style>

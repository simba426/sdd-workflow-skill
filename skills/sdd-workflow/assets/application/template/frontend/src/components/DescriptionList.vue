<script setup lang="ts">
export interface DescriptionItem {
  label: string
  value: string
  mono?: boolean
}

const { items, columns = 2 } = defineProps<{
  items: readonly DescriptionItem[]
  columns?: 1 | 2 | 3
}>()
</script>

<template>
  <dl class="ds-desc-grid" :style="{ gridTemplateColumns: `repeat(${columns}, minmax(0, 1fr))` }">
    <div v-for="item in items" :key="item.label" class="ds-desc-cell">
      <dt class="ds-desc-label">{{ item.label }}</dt>
      <dd :class="['ds-desc-value', { 'ds-mono': item.mono }]">{{ item.value }}</dd>
    </div>
  </dl>
</template>

<style scoped>
.ds-desc-grid {
  margin: 0;
  display: grid;
  gap: 16px 24px;
}

.ds-desc-cell {
  min-width: 0;
  padding-bottom: 12px;
  border-bottom: 1px solid var(--ds-border-default);
}

.ds-desc-label {
  font-size: var(--ds-font-size-sm);
  color: var(--ds-text-muted);
  margin-bottom: 4px;
}

.ds-desc-value {
  margin: 0;
  color: var(--ds-text-primary);
  font-weight: 500;
  word-break: break-word;
}

@media (max-width: 720px) {
  .ds-desc-grid {
    grid-template-columns: minmax(0, 1fr) !important;
  }
}
</style>

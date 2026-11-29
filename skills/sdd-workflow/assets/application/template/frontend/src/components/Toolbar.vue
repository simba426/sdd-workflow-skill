<script setup lang="ts">
const { selectedCount = 0 } = defineProps<{
  selectedCount?: number
}>()

const emit = defineEmits<{
  clearSelection: []
}>()
</script>

<template>
  <div class="ds-toolbar">
    <div class="ds-toolbar-left">
      <template v-if="selectedCount > 0">
        <span class="ds-selection-pill ds-tabular">已选 {{ selectedCount }} 项</span>
        <slot name="bulk" />
        <button type="button" class="ds-btn ds-btn-ghost" @click="emit('clearSelection')">取消选择</button>
      </template>
      <slot v-else name="left" />
    </div>
    <div class="ds-toolbar-right">
      <slot name="right" />
    </div>
  </div>
</template>

<style scoped>
.ds-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
}

.ds-toolbar-left,
.ds-toolbar-right {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.ds-selection-pill {
  padding: 4px 10px;
  border-radius: var(--ds-radius-pill);
  background: var(--ds-accent-soft);
  color: var(--ds-accent-text);
  font-size: var(--ds-font-size-sm);
  font-weight: 600;
}
</style>

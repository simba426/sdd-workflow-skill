<script setup lang="ts">
import { computed } from 'vue'

const page = defineModel<number>('page', { required: true })
const pageSize = defineModel<number>('pageSize', { required: true })

const { total, pageSizes = [5, 10, 20] } = defineProps<{
  total: number
  pageSizes?: readonly number[]
}>()

const totalPages = computed(() => Math.max(1, Math.ceil(total / pageSize.value)))

function go(target: number) {
  page.value = Math.min(totalPages.value, Math.max(1, target))
}

function changeSize(event: Event) {
  pageSize.value = Number((event.target as HTMLSelectElement).value)
  page.value = 1
}
</script>

<template>
  <nav class="ds-pagination" aria-label="分页导航">
    <span class="ds-pagination-summary ds-tabular">
      共 {{ total }} 条 · 第 {{ page }} / {{ totalPages }} 页
    </span>
    <div class="ds-pagination-controls">
      <label for="ds-page-size" class="ds-sr-only">每页条数</label>
      <select id="ds-page-size" :value="pageSize" class="ds-select ds-page-select" @change="changeSize">
        <option v-for="size in pageSizes" :key="size" :value="size">{{ size }} 条/页</option>
      </select>
      <button type="button" class="ds-btn" :disabled="page <= 1" @click="go(page - 1)">上一页</button>
      <button type="button" class="ds-btn" :disabled="page >= totalPages" @click="go(page + 1)">下一页</button>
    </div>
  </nav>
</template>

<style scoped>
.ds-pagination {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
}

.ds-pagination-summary {
  font-size: var(--ds-font-size-sm);
  color: var(--ds-text-muted);
}

.ds-pagination-controls {
  display: flex;
  align-items: center;
  gap: 8px;
}

.ds-page-select {
  width: auto;
  min-width: 100px;
}

.ds-sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border: 0;
}
</style>

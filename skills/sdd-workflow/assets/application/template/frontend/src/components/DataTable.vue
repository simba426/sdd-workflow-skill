<script setup lang="ts" generic="T extends { id: string }">
import { computed } from 'vue'
import EmptyState from './EmptyState.vue'
import ErrorState from './ErrorState.vue'

export interface TableColumn {
  key: string
  label: string
  width?: string
  align?: 'left' | 'right'
}

const selectedIds = defineModel<string[]>('selectedIds', { default: () => [] })

const {
  columns,
  rows,
  loading = false,
  errorMessage = '',
  errorCode = '',
  requestId = '',
  selectable = false,
  emptyTitle = '暂无匹配的记录',
  emptyDescription = '调整筛选条件，或创建一条新的记录。',
  emptyActionLabel = ''
} = defineProps<{
  columns: readonly TableColumn[]
  rows: readonly T[]
  loading?: boolean
  errorMessage?: string
  errorCode?: string
  requestId?: string
  selectable?: boolean
  emptyTitle?: string
  emptyDescription?: string
  emptyActionLabel?: string
}>()

const emit = defineEmits<{
  retry: []
  emptyAction: []
}>()

const allSelected = computed(() =>
  rows.length > 0 && rows.every(row => selectedIds.value.includes(row.id))
)

function toggleAll(event: Event) {
  const checked = (event.target as HTMLInputElement).checked
  if (checked) {
    const merged = new Set([...selectedIds.value, ...rows.map(r => r.id)])
    selectedIds.value = [...merged]
  } else {
    const visibleSet = new Set(rows.map(r => r.id))
    selectedIds.value = selectedIds.value.filter(id => !visibleSet.has(id))
  }
}

function toggleRow(id: string, event: Event) {
  const checked = (event.target as HTMLInputElement).checked
  if (checked) {
    selectedIds.value = [...selectedIds.value, id]
  } else {
    selectedIds.value = selectedIds.value.filter(item => item !== id)
  }
}
</script>

<template>
  <div class="ds-table-frame">
    <ErrorState
      v-if="errorMessage"
      title="列表数据加载失败"
      :description="errorMessage"
      :code="errorCode"
      :request-id="requestId"
      @retry="emit('retry')"
    />

    <div v-else-if="loading" class="ds-table-skeleton" role="status" aria-live="polite">
      <div v-for="n in 5" :key="n" class="ds-skeleton-row">
        <span class="ds-skeleton-bar ds-w-sm" />
        <span class="ds-skeleton-bar ds-w-lg" />
        <span class="ds-skeleton-bar ds-w-md" />
      </div>
    </div>

    <EmptyState
      v-else-if="rows.length === 0"
      :title="emptyTitle"
      :description="emptyDescription"
      :action-label="emptyActionLabel"
      @action="emit('emptyAction')"
    />

    <div v-else class="ds-table-scroll">
      <table class="ds-table">
        <thead>
          <tr>
            <th v-if="selectable" class="ds-th ds-th-check">
              <input
                type="checkbox"
                class="ds-checkbox"
                :checked="allSelected"
                aria-label="全选当前页记录"
                @change="toggleAll"
              />
            </th>
            <th
              v-for="col in columns"
              :key="col.key"
              :style="col.width ? { width: col.width } : undefined"
              :class="['ds-th', col.align === 'right' ? 'ds-align-right' : '']"
            >
              {{ col.label }}
            </th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="row in rows" :key="row.id" class="ds-tr">
            <td v-if="selectable" class="ds-td ds-td-check">
              <input
                type="checkbox"
                class="ds-checkbox"
                :checked="selectedIds.includes(row.id)"
                :aria-label="`选择 ${row.id}`"
                @change="toggleRow(row.id, $event)"
              />
            </td>
            <td
              v-for="col in columns"
              :key="col.key"
              :class="['ds-td', col.align === 'right' ? 'ds-align-right' : '']"
            >
              <slot :name="`cell-${col.key}`" :row="row">
                {{ (row as Record<string, unknown>)[col.key] }}
              </slot>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<style scoped>
.ds-table-frame {
  background: var(--ds-bg-surface);
  border: 1px solid var(--ds-border-default);
  border-radius: var(--ds-radius-md);
  box-shadow: var(--ds-shadow-sm);
  overflow: hidden;
}

.ds-table-scroll {
  width: 100%;
  overflow-x: auto;
}

.ds-table {
  width: 100%;
  border-collapse: collapse;
  text-align: left;
}

.ds-th {
  padding: var(--ds-cell-py) var(--ds-cell-px);
  background: var(--ds-bg-subtle);
  color: var(--ds-text-muted);
  font-size: var(--ds-font-size-sm);
  font-weight: 600;
  border-bottom: 1px solid var(--ds-border-default);
  white-space: nowrap;
}

.ds-td {
  padding: var(--ds-cell-py) var(--ds-cell-px);
  height: var(--ds-row-height);
  border-bottom: 1px solid var(--ds-border-default);
  color: var(--ds-text-primary);
  vertical-align: middle;
}

.ds-tr:last-child .ds-td {
  border-bottom: 0;
}

.ds-tr:nth-child(even) .ds-td {
  background: var(--ds-bg-zebra);
}

.ds-tr:hover .ds-td {
  background: var(--ds-bg-hover);
}

.ds-th-check,
.ds-td-check {
  width: 42px;
  text-align: center;
}

.ds-align-right {
  text-align: right;
}

.ds-checkbox {
  width: 16px;
  height: 16px;
  accent-color: var(--ds-accent);
  cursor: pointer;
}

.ds-table-skeleton {
  padding: var(--ds-panel-padding);
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.ds-skeleton-row {
  display: flex;
  gap: 14px;
  align-items: center;
}

.ds-skeleton-bar {
  height: 14px;
  border-radius: var(--ds-radius-xs);
  background: var(--ds-bg-subtle);
  display: inline-block;
}

.ds-w-sm { width: 18%; }
.ds-w-md { width: 28%; }
.ds-w-lg { width: 46%; }
</style>

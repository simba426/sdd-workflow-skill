<script setup lang="ts">
import { computed } from 'vue'
import UiIcon from './UiIcon.vue'

export interface FilterOption {
  label: string
  value: string
}

const keyword = defineModel<string>('keyword', { default: '' })
const environment = defineModel<string>('environment', { default: '' })
const status = defineModel<string>('status', { default: '' })

const {
  searchPlaceholder = '搜索服务名、发布单号或负责人',
  environmentOptions = [],
  statusOptions = []
} = defineProps<{
  searchPlaceholder?: string
  environmentOptions?: readonly FilterOption[]
  statusOptions?: readonly FilterOption[]
}>()

const emit = defineEmits<{
  reset: []
}>()

const activeFilterCount = computed(() =>
  [keyword.value.trim(), environment.value, status.value].filter(Boolean).length
)

function handleReset() {
  keyword.value = ''
  environment.value = ''
  status.value = ''
  emit('reset')
}
</script>

<template>
  <form class="ds-filter-bar" role="search" @submit.prevent>
    <div class="ds-filter-field ds-filter-search">
      <label for="ds-filter-keyword" class="ds-filter-label">关键词</label>
      <div class="ds-search-box">
        <UiIcon name="search" :size="15" class="ds-search-icon" />
        <input
          id="ds-filter-keyword"
          v-model="keyword"
          type="search"
          class="ds-input ds-search-input"
          :placeholder="searchPlaceholder"
        />
      </div>
    </div>

    <div v-if="environmentOptions.length" class="ds-filter-field">
      <label for="ds-filter-env" class="ds-filter-label">目标环境</label>
      <select id="ds-filter-env" v-model="environment" class="ds-select">
        <option value="">全部环境</option>
        <option v-for="opt in environmentOptions" :key="opt.value" :value="opt.value">
          {{ opt.label }}
        </option>
      </select>
    </div>

    <div v-if="statusOptions.length" class="ds-filter-field">
      <label for="ds-filter-status" class="ds-filter-label">发布状态</label>
      <select id="ds-filter-status" v-model="status" class="ds-select">
        <option value="">全部状态</option>
        <option v-for="opt in statusOptions" :key="opt.value" :value="opt.value">
          {{ opt.label }}
        </option>
      </select>
    </div>

    <div class="ds-filter-actions">
      <button
        v-if="activeFilterCount > 0"
        type="button"
        class="ds-btn ds-btn-ghost"
        @click="handleReset"
      >
        重置筛选 ({{ activeFilterCount }})
      </button>
    </div>
  </form>
</template>

<style scoped>
.ds-filter-bar {
  display: flex;
  align-items: flex-end;
  gap: 12px;
  flex-wrap: wrap;
}

.ds-filter-field {
  display: flex;
  flex-direction: column;
  gap: 5px;
  min-width: 156px;
}

.ds-filter-search {
  flex: 1 1 260px;
}

.ds-filter-label {
  font-size: var(--ds-font-size-sm);
  color: var(--ds-text-secondary);
  font-weight: 500;
}

.ds-search-box {
  position: relative;
  display: flex;
  align-items: center;
}

.ds-search-icon {
  position: absolute;
  left: 11px;
  color: var(--ds-text-muted);
  pointer-events: none;
}

.ds-search-input {
  padding-left: 34px;
}

.ds-filter-actions {
  display: flex;
  align-items: center;
  min-height: 36px;
}
</style>

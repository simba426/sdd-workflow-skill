<script setup lang="ts">
import { computed, ref, shallowRef, watch } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import { useToast } from '../composables/useToast'
import {
  ENVIRONMENT_LABELS,
  STATUS_META,
  type ReleaseDraft,
  type ReleaseRecord,
  useReleasesStore
} from '../stores/releases'
import ConfirmDialog from '../components/ConfirmDialog.vue'
import DataTable, { type TableColumn } from '../components/DataTable.vue'
import FilterBar from '../components/FilterBar.vue'
import FormDrawer from '../components/FormDrawer.vue'
import PageHeader from '../components/PageHeader.vue'
import PaginationControls from '../components/PaginationControls.vue'
import ReleaseFormFields from '../components/ReleaseFormFields.vue'
import StatusTag from '../components/StatusTag.vue'
import Toolbar from '../components/Toolbar.vue'
import UiIcon from '../components/UiIcon.vue'

const route = useRoute()
const releases = useReleasesStore()
const toast = useToast()

const keyword = shallowRef('')
const envFilter = shallowRef('')
const statusFilter = shallowRef('')
const page = shallowRef(1)
const pageSize = shallowRef(5)
const selectedIds = ref<string[]>([])

const drawerOpen = shallowRef(false)
const editingId = shallowRef<string | null>(null)
const draft = ref<ReleaseDraft>({
  service: '',
  version: 'v1.0.0',
  environment: 'canary',
  owner: '',
  team: '云原生底座组',
  changeRef: 'CHG-421',
  summary: ''
})
const formErrors = ref<Partial<Record<keyof ReleaseDraft, string>>>({})

const confirmOpen = shallowRef(false)
const pendingArchiveIds = ref<string[]>([])

const ENV_OPTIONS = Object.entries(ENVIRONMENT_LABELS).map(([value, label]) => ({ value, label }))
const STATUS_OPTIONS = Object.entries(STATUS_META).map(([value, meta]) => ({ value, label: meta.label }))

const COLUMNS: readonly TableColumn[] = [
  { key: 'id', label: '发布单号', width: '108px' },
  { key: 'service', label: '服务与说明' },
  { key: 'environment', label: '环境', width: '104px' },
  { key: 'owner', label: '负责人', width: '112px' },
  { key: 'status', label: '状态', width: '126px' },
  { key: 'actions', label: '操作', width: '164px', align: 'right' }
]

const filtered = computed(() => {
  const q = keyword.value.trim().toLowerCase()
  return releases.activeRecords.filter(item => {
    if (envFilter.value && item.environment !== envFilter.value) return false
    if (statusFilter.value && item.status !== statusFilter.value) return false
    if (!q) return true
    return (
      item.id.toLowerCase().includes(q) ||
      item.service.toLowerCase().includes(q) ||
      item.owner.toLowerCase().includes(q) ||
      item.summary.toLowerCase().includes(q)
    )
  })
})

const paginated = computed(() =>
  filtered.value.slice((page.value - 1) * pageSize.value, page.value * pageSize.value)
)

watch([keyword, envFilter, statusFilter], () => {
  page.value = 1
  selectedIds.value = []
})

function withQuery(path: string) {
  return { path, query: route.query }
}

function openCreateDrawer() {
  editingId.value = null
  draft.value = {
    service: '',
    version: 'v1.0.0',
    environment: 'canary',
    owner: '',
    team: '云原生底座组',
    changeRef: 'CHG-421',
    summary: ''
  }
  formErrors.value = {}
  drawerOpen.value = true
}

function openEditDrawer(row: ReleaseRecord) {
  editingId.value = row.id
  draft.value = {
    service: row.service,
    version: row.version,
    environment: row.environment,
    owner: row.owner,
    team: row.team,
    changeRef: row.changeRef,
    summary: row.summary
  }
  formErrors.value = {}
  drawerOpen.value = true
}

function validateDraft(): boolean {
  const next: Partial<Record<keyof ReleaseDraft, string>> = {}
  if (!draft.value.service.trim()) next.service = '请填写服务名称'
  if (!draft.value.version.trim()) next.version = '请填写目标版本号'
  if (!draft.value.owner.trim()) next.owner = '请填写发布负责人'
  if (!draft.value.summary.trim()) next.summary = '请填写变更说明与影响面'
  formErrors.value = next
  return Object.keys(next).length === 0
}

function saveDrawer() {
  if (!validateDraft()) return
  if (editingId.value) {
    releases.updateRelease(editingId.value, draft.value)
    toast.success(`已更新 ${editingId.value}`)
  } else {
    const created = releases.createRelease(draft.value)
    toast.success(`已创建发布单 ${created.id}`)
  }
  drawerOpen.value = false
}

function requestArchive(ids: string[]) {
  pendingArchiveIds.value = ids
  confirmOpen.value = true
}

function executeArchive() {
  const count = releases.archiveReleases(pendingArchiveIds.value)
  selectedIds.value = selectedIds.value.filter(id => !pendingArchiveIds.value.includes(id))
  const maxPage = Math.max(1, Math.ceil(filtered.value.length / pageSize.value))
  if (page.value > maxPage) page.value = maxPage
  toast.success(`已归档 ${count} 条发布单`)
}

function clearFilters() {
  keyword.value = ''
  envFilter.value = ''
  statusFilter.value = ''
}
</script>

<template>
  <div class="ds-stack">
    <PageHeader
      title="发布单列表"
      description="检索、筛选并批量管理各环境服务发布单，支持右侧抽屉快速创建或编辑。"
    >
      <template #actions>
        <button type="button" class="ds-btn ds-btn-primary" @click="openCreateDrawer">
          <UiIcon name="plus" :size="15" />
          <span>抽屉新建发布</span>
        </button>
      </template>
    </PageHeader>

    <section class="ds-panel ds-stack">
      <FilterBar
        v-model:keyword="keyword"
        v-model:environment="envFilter"
        v-model:status="statusFilter"
        :environment-options="ENV_OPTIONS"
        :status-options="STATUS_OPTIONS"
      />

      <Toolbar :selected-count="selectedIds.length" @clear-selection="selectedIds = []">
        <template #left>
          <span class="ds-result-count ds-tabular">当前匹配 {{ filtered.length }} 条活跃发布单</span>
        </template>
        <template #bulk>
          <button type="button" class="ds-btn ds-btn-danger" @click="requestArchive([...selectedIds])">
            <UiIcon name="archive" :size="14" />
            <span>批量归档</span>
          </button>
        </template>
        <template #right>
          <RouterLink :to="withQuery('/create')" class="ds-btn">完整页面创建</RouterLink>
        </template>
      </Toolbar>
    </section>

    <DataTable
      v-model:selected-ids="selectedIds"
      :columns="COLUMNS"
      :rows="paginated"
      selectable
      empty-title="没有符合筛选条件的发布单"
      empty-description="可清空当前筛选条件查看全部记录，或直接创建新的发布单。"
      empty-action-label="清空筛选条件"
      @empty-action="clearFilters"
    >
      <template #cell-id="{ row }">
        <RouterLink :to="withQuery(`/releases/${row.id}`)" class="ds-mono ds-strong-link">{{ row.id }}</RouterLink>
      </template>
      <template #cell-service="{ row }">
        <div class="ds-service-block">
          <div class="ds-service-line">
            <strong>{{ row.service }}</strong>
            <span class="ds-mono ds-ver">{{ row.version }}</span>
            <span class="ds-mono ds-chg">{{ row.changeRef }}</span>
          </div>
          <p class="ds-summary-line">{{ row.summary }}</p>
        </div>
      </template>
      <template #cell-environment="{ row }">
        <span class="ds-secondary">{{ ENVIRONMENT_LABELS[row.environment] }}</span>
      </template>
      <template #cell-owner="{ row }">
        <div class="ds-owner-cell">
          <span>{{ row.owner }}</span>
          <span class="ds-muted">{{ row.team }}</span>
        </div>
      </template>
      <template #cell-status="{ row }">
        <StatusTag :label="STATUS_META[row.status].label" :tone="STATUS_META[row.status].tone" />
      </template>
      <template #cell-actions="{ row }">
        <div class="ds-row-actions">
          <button type="button" class="ds-btn ds-btn-ghost" @click="openEditDrawer(row)">编辑</button>
          <button type="button" class="ds-btn ds-btn-ghost ds-danger-link" @click="requestArchive([row.id])">
            归档
          </button>
        </div>
      </template>
    </DataTable>

    <PaginationControls v-model:page="page" v-model:page-size="pageSize" :total="filtered.length" />

    <FormDrawer
      v-model:open="drawerOpen"
      :title="editingId ? `编辑发布单 ${editingId}` : '新建服务发布单'"
      description="所有带星号字段均为必填项，保存后立即同步到当前列表。"
      :confirm-label="editingId ? '保存修改' : '创建发布单'"
      @submit="saveDrawer"
    >
      <ReleaseFormFields v-model:draft="draft" :errors="formErrors" />
    </FormDrawer>

    <ConfirmDialog
      v-model:open="confirmOpen"
      title="确认归档发布单"
      :message="`确定将选中的 ${pendingArchiveIds.length} 条发布单移入归档记录吗？归档后将不再出现在活跃列表中。`"
      confirm-label="确认归档"
      tone="danger"
      @confirm="executeArchive"
    />
  </div>
</template>

<style scoped>
.ds-result-count {
  font-size: var(--ds-font-size-sm);
  color: var(--ds-text-muted);
}

.ds-strong-link {
  font-weight: 600;
  white-space: nowrap;
}

.ds-service-block {
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.ds-service-line {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.ds-ver,
.ds-chg {
  padding: 1px 6px;
  border-radius: var(--ds-radius-xs);
  background: var(--ds-bg-subtle);
  color: var(--ds-text-secondary);
  font-size: 12px;
}

.ds-summary-line {
  margin: 0;
  color: var(--ds-text-muted);
  font-size: var(--ds-font-size-sm);
}

.ds-owner-cell {
  display: flex;
  flex-direction: column;
  line-height: 1.35;
}

.ds-secondary {
  color: var(--ds-text-secondary);
  font-size: var(--ds-font-size-sm);
}

.ds-muted {
  color: var(--ds-text-muted);
  font-size: 12px;
}

.ds-row-actions {
  display: inline-flex;
  justify-content: flex-end;
  gap: 4px;
}

.ds-danger-link {
  color: var(--ds-danger-text);
}
</style>

<script setup lang="ts">
import { computed, ref, shallowRef } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { useToast } from '../composables/useToast'
import { ENVIRONMENT_LABELS, STATUS_META, type ReleaseDraft, useReleasesStore } from '../stores/releases'
import ConfirmDialog from '../components/ConfirmDialog.vue'
import DescriptionList, { type DescriptionItem } from '../components/DescriptionList.vue'
import EmptyState from '../components/EmptyState.vue'
import FormDrawer from '../components/FormDrawer.vue'
import PageHeader from '../components/PageHeader.vue'
import ReleaseFormFields from '../components/ReleaseFormFields.vue'
import StatusTag from '../components/StatusTag.vue'
import UiIcon from '../components/UiIcon.vue'

const route = useRoute()
const router = useRouter()
const releases = useReleasesStore()
const toast = useToast()

const current = computed(() => {
  const id = String(route.params.id || 'REL-2048')
  return releases.findById(id)
})

const metadataItems = computed<DescriptionItem[]>(() => {
  if (!current.value) return []
  const item = current.value
  return [
    { label: '发布单号', value: item.id, mono: true },
    { label: '服务标识', value: item.service, mono: true },
    { label: '目标版本', value: item.version, mono: true },
    { label: '提交摘要 (Git SHA)', value: item.commitSha, mono: true },
    { label: '目标环境', value: ENVIRONMENT_LABELS[item.environment] },
    { label: '关联变更单', value: item.changeRef, mono: true },
    { label: '发布负责人', value: `${item.owner} · ${item.team}` },
    { label: '最近更新时间', value: item.updatedAt, mono: true }
  ]
})

const rollbackOpen = shallowRef(false)
const editOpen = shallowRef(false)
const draft = ref<ReleaseDraft>({
  service: '',
  version: '',
  environment: 'production',
  owner: '',
  team: '',
  changeRef: '',
  summary: ''
})
const errors = ref<Partial<Record<keyof ReleaseDraft, string>>>({})

function openEdit() {
  if (!current.value) return
  draft.value = {
    service: current.value.service,
    version: current.value.version,
    environment: current.value.environment,
    owner: current.value.owner,
    team: current.value.team,
    changeRef: current.value.changeRef,
    summary: current.value.summary
  }
  errors.value = {}
  editOpen.value = true
}

function saveEdit() {
  if (!current.value) return
  const next: Partial<Record<keyof ReleaseDraft, string>> = {}
  if (!draft.value.service.trim()) next.service = '请填写服务名称'
  if (!draft.value.version.trim()) next.version = '请填写目标版本号'
  if (!draft.value.owner.trim()) next.owner = '请填写发布负责人'
  if (!draft.value.summary.trim()) next.summary = '请填写变更说明'
  errors.value = next
  if (Object.keys(next).length > 0) return
  releases.updateRelease(current.value.id, draft.value)
  editOpen.value = false
  toast.success('发布单信息已更新')
}

function confirmRollback() {
  if (!current.value) return
  if (releases.rollbackRelease(current.value.id)) {
    toast.success(`${current.value.id} 已执行安全回滚`)
  }
}

function stepTone(status: 'done' | 'active' | 'waiting' | 'failed') {
  if (status === 'done') return 'success'
  if (status === 'active') return 'info'
  if (status === 'failed') return 'danger'
  return 'neutral'
}

function stepLabel(status: 'done' | 'active' | 'waiting' | 'failed') {
  return { done: '已完成', active: '执行中', waiting: '待执行', failed: '未通过' }[status]
}
</script>

<template>
  <EmptyState
    v-if="!current"
    title="未找到该发布单"
    description="该发布单可能已归档或编号不存在，请返回发布列表重新选择。"
    action-label="返回发布列表"
    @action="router.push({ path: '/releases', query: route.query })"
  />

  <div v-else class="ds-stack">
    <PageHeader
      :breadcrumb="`发布列表 / ${current.id}`"
      :title="`${current.service} (${current.version})`"
      :description="current.summary"
    >
      <template #badge>
        <StatusTag :label="STATUS_META[current.status].label" :tone="STATUS_META[current.status].tone" />
      </template>
      <template #actions>
        <RouterLink :to="{ path: '/releases', query: route.query }" class="ds-btn">返回列表</RouterLink>
        <button type="button" class="ds-btn" @click="openEdit">
          <UiIcon name="edit" :size="15" />
          <span>编辑变更说明</span>
        </button>
        <button
          v-if="current.status !== 'rolled_back'"
          type="button"
          class="ds-btn ds-btn-danger"
          @click="rollbackOpen = true"
        >
          <UiIcon name="rollback" :size="15" />
          <span>执行回滚</span>
        </button>
      </template>
    </PageHeader>

    <section class="ds-panel ds-panel-accented ds-stack" aria-labelledby="detail-meta-heading">
      <h2 id="detail-meta-heading" class="ds-block-title">发布契约与制品元数据</h2>
      <DescriptionList :items="metadataItems" :columns="2" />
    </section>

    <section class="ds-panel ds-stack" aria-labelledby="detail-steps-heading">
      <h2 id="detail-steps-heading" class="ds-block-title">分阶段验证与推进记录</h2>
      <ol class="ds-step-list">
        <li v-for="step in current.steps" :key="step.name" class="ds-step-item">
          <div class="ds-step-header">
            <strong>{{ step.name }}</strong>
            <div class="ds-step-badges">
              <span class="ds-mono ds-step-duration">{{ step.duration }}</span>
              <StatusTag :label="stepLabel(step.status)" :tone="stepTone(step.status)" />
            </div>
          </div>
          <p class="ds-step-detail">{{ step.detail }}</p>
        </li>
      </ol>
    </section>

    <FormDrawer
      v-model:open="editOpen"
      :title="`编辑 ${current.id}`"
      description="修改后的元数据将同步体现在列表与详情视图。"
      confirm-label="保存修改"
      @submit="saveEdit"
    >
      <ReleaseFormFields v-model:draft="draft" :errors="errors" />
    </FormDrawer>

    <ConfirmDialog
      v-model:open="rollbackOpen"
      title="确认执行版本回滚"
      :message="`即将把 ${current.service} 从 ${current.version} 回滚至上一稳定版本，并冻结当前灰度流量。是否继续？`"
      confirm-label="立即回滚"
      tone="danger"
      @confirm="confirmRollback"
    />
  </div>
</template>

<style scoped>
.ds-block-title {
  margin: 0;
  font-size: var(--ds-font-size-h2);
  font-weight: 600;
}

.ds-step-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.ds-step-item {
  padding: 14px 16px;
  border-radius: var(--ds-radius-sm);
  border: 1px solid var(--ds-border-default);
  background: var(--ds-bg-subtle);
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.ds-step-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
}

.ds-step-badges {
  display: inline-flex;
  align-items: center;
  gap: 10px;
}

.ds-step-duration {
  font-size: var(--ds-font-size-sm);
  color: var(--ds-text-muted);
}

.ds-step-detail {
  margin: 0;
  color: var(--ds-text-secondary);
  font-size: var(--ds-font-size-sm);
}
</style>

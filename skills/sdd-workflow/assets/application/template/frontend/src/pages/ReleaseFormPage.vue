<script setup lang="ts">
import { ref, shallowRef } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useToast } from '../composables/useToast'
import { type ReleaseDraft, useReleasesStore } from '../stores/releases'
import FormDrawer from '../components/FormDrawer.vue'
import PageHeader from '../components/PageHeader.vue'
import ReleaseFormFields from '../components/ReleaseFormFields.vue'

const route = useRoute()
const router = useRouter()
const releases = useReleasesStore()
const toast = useToast()

const draft = ref<ReleaseDraft>({
  service: '',
  version: 'v1.2.0',
  environment: 'canary',
  owner: '',
  team: '交易清结算组',
  changeRef: 'CHG-425',
  summary: ''
})

const errors = ref<Partial<Record<keyof ReleaseDraft, string>>>({})
const drawerCompareOpen = shallowRef(false)

function validate(): boolean {
  const next: Partial<Record<keyof ReleaseDraft, string>> = {}
  if (!draft.value.service.trim()) next.service = '请填写服务名称'
  if (!/^v?\d+\.\d+\.\d+/.test(draft.value.version.trim())) next.version = '请使用语义化版本号，例如 v1.2.0'
  if (!draft.value.owner.trim()) next.owner = '请填写发布负责人'
  if (draft.value.summary.trim().length < 8) next.summary = '请至少填写 8 个字符的变更说明与回滚条件'
  errors.value = next
  return Object.keys(next).length === 0
}

function submitFullPage() {
  if (!validate()) return
  const created = releases.createRelease(draft.value)
  toast.success(`发布单 ${created.id} 已创建`)
  router.push({ path: `/releases/${created.id}`, query: route.query })
}
</script>

<template>
  <div class="ds-stack">
    <PageHeader
      title="新建服务发布单"
      description="演示完整页面分栏表单校验与右侧抽屉表单复用同一套字段契约。"
    >
      <template #actions>
        <button type="button" class="ds-btn" @click="drawerCompareOpen = true">在右侧抽屉中预览同一表单</button>
      </template>
    </PageHeader>

    <div class="ds-two-col">
      <form class="ds-panel ds-stack" novalidate @submit.prevent="submitFullPage">
        <ReleaseFormFields v-model:draft="draft" :errors="errors" />
        <div class="ds-form-footer">
          <button
            type="button"
            class="ds-btn"
            @click="router.push({ path: '/releases', query: route.query })"
          >
            取消
          </button>
          <button type="submit" class="ds-btn ds-btn-primary">创建发布单</button>
        </div>
      </form>

      <aside class="ds-panel ds-guide-card">
        <h2 class="ds-guide-title">发布前核对清单</h2>
        <ul class="ds-guide-list">
          <li>确认关联 OpenSpec 变更单已完成契约与任务审批（Gate B）。</li>
          <li>生产环境发布单提交后自动进入“待审批”状态，不会直接切流。</li>
          <li>金丝雀与预发环境提交后立即启动实例健康探针与日志追踪。</li>
        </ul>
      </aside>
    </div>

    <FormDrawer
      v-model:open="drawerCompareOpen"
      title="抽屉模式发布表单"
      description="与整页表单共享同一组件与校验规则，适用于不离开列表上下文的快捷编辑。"
      confirm-label="创建发布单"
      @submit="submitFullPage"
    >
      <ReleaseFormFields v-model:draft="draft" :errors="errors" />
    </FormDrawer>
  </div>
</template>

<style scoped>
.ds-form-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  padding-top: 12px;
  border-top: 1px solid var(--ds-border-default);
}

.ds-guide-card {
  align-self: start;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.ds-guide-title {
  margin: 0;
  font-size: var(--ds-font-size-h2);
  font-weight: 600;
}

.ds-guide-list {
  margin: 0;
  padding-left: 18px;
  color: var(--ds-text-secondary);
  display: flex;
  flex-direction: column;
  gap: 8px;
}
</style>

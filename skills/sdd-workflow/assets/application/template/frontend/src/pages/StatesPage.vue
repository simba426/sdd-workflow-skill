<script setup lang="ts">
import { shallowRef } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useToast } from '../composables/useToast'
import DataTable, { type TableColumn } from '../components/DataTable.vue'
import EmptyState from '../components/EmptyState.vue'
import ErrorState from '../components/ErrorState.vue'
import PageHeader from '../components/PageHeader.vue'

type Scene = 'loading' | 'empty' | 'error' | 'permission'

const route = useRoute()
const router = useRouter()
const toast = useToast()
const activeScene = shallowRef<Scene>('loading')

const SCENES: { id: Scene, label: string }[] = [
  { id: 'loading', label: '加载骨架 (Loading)' },
  { id: 'empty', label: '空数据引导 (Empty)' },
  { id: 'error', label: '接口故障诊断 (Error)' },
  { id: 'permission', label: '无权限拦截 (403)' }
]

const COLUMNS: readonly TableColumn[] = [
  { key: 'id', label: '编号' },
  { key: 'name', label: '资源名称' },
  { key: 'status', label: '状态' }
]

function handleRetry() {
  toast.success('已重新发起数据请求')
}

function handleRequestRole() {
  toast.success('已提交生产审批员角色申请单')
}
</script>

<template>
  <div class="ds-stack">
    <PageHeader
      title="界面状态与异常规范"
      description="集中验证 SDD UI 契约要求的四类关键交互状态：加载中、空数据、错误诊断与权限边界。"
    />

    <div class="ds-scene-tabs" role="tablist" aria-label="界面状态切换">
      <button
        v-for="scene in SCENES"
        :key="scene.id"
        type="button"
        role="tab"
        :aria-selected="activeScene === scene.id"
        :class="['ds-scene-tab', { 'is-active': activeScene === scene.id }]"
        @click="activeScene = scene.id"
      >
        {{ scene.label }}
      </button>
    </div>

    <section class="ds-panel" aria-live="polite">
      <template v-if="activeScene === 'loading'">
        <h2 class="ds-scene-heading">正在同步跨区域部署状态</h2>
        <p class="ds-scene-note">保留表格容器几何尺寸，避免异步返回后产生版面跳动（CLS）。</p>
        <DataTable :columns="COLUMNS" :rows="[]" loading />
      </template>

      <template v-else-if="activeScene === 'empty'">
        <EmptyState
          title="当前环境尚未创建任何发布单"
          description="首次接入服务后，可通过新建发布单执行契约校验、金丝雀观测与滚动上线。"
          action-label="创建第一条发布单"
          @action="router.push({ path: '/create', query: route.query })"
        />
      </template>

      <template v-else-if="activeScene === 'error'">
        <ErrorState
          title="无法读取上游集群健康快照"
          description="控制面网关在 15 秒内未响应。请核查网络连接，或携带下方关联 ID 检索后端请求日志。"
          code="upstream_error"
          request-id="req-7f3a910c4b2e"
          retry-label="重试同步"
          @retry="handleRetry"
        />
      </template>

      <template v-else>
        <EmptyState
          icon="lock"
          title="需要生产发布审批员权限"
          description="当前账号仅具备只读观察权限，无法直接放行生产环境变更或修改全局冻结窗口。"
          action-label="申请审批员权限"
          @action="handleRequestRole"
        />
      </template>
    </section>
  </div>
</template>

<style scoped>
.ds-scene-tabs {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.ds-scene-tab {
  padding: 7px 14px;
  border-radius: var(--ds-radius-pill);
  border: 1px solid var(--ds-border-default);
  background: var(--ds-bg-surface);
  color: var(--ds-text-secondary);
  font-family: inherit;
  font-size: var(--ds-font-size-sm);
  font-weight: 500;
  cursor: pointer;
}

.ds-scene-tab:hover {
  background: var(--ds-bg-hover);
  color: var(--ds-text-primary);
}

.ds-scene-tab.is-active {
  background: var(--ds-accent);
  border-color: var(--ds-accent);
  color: var(--ds-on-accent);
}

.ds-scene-heading {
  margin: 0 0 4px;
  font-size: var(--ds-font-size-h2);
  font-weight: 600;
}

.ds-scene-note {
  margin: 0 0 14px;
  color: var(--ds-text-muted);
  font-size: var(--ds-font-size-sm);
}
</style>

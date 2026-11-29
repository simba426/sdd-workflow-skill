<script setup lang="ts">
import { computed, shallowRef } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import { api } from '../api/client'
import { useToast } from '../composables/useToast'
import { ENVIRONMENT_LABELS, STATUS_META, useReleasesStore } from '../stores/releases'
import DataTable, { type TableColumn } from '../components/DataTable.vue'
import PageHeader from '../components/PageHeader.vue'
import StatCard from '../components/StatCard.vue'
import StatusTag from '../components/StatusTag.vue'
import UiIcon from '../components/UiIcon.vue'

const route = useRoute()
const releases = useReleasesStore()
const checkingHealth = shallowRef(false)

const recentRows = computed(() => releases.activeRecords.slice(0, 5))

const envDistribution = computed(() => {
  const active = releases.activeRecords
  const total = Math.max(1, active.length)
  return (['production', 'canary', 'staging'] as const).map(env => {
    const count = active.filter(item => item.environment === env).length
    return {
      env,
      label: ENVIRONMENT_LABELS[env],
      count,
      percent: Math.round((count / total) * 100)
    }
  })
})

const COLUMNS: readonly TableColumn[] = [
  { key: 'id', label: '发布单号', width: '116px' },
  { key: 'service', label: '服务与版本' },
  { key: 'environment', label: '环境', width: '104px' },
  { key: 'status', label: '当前状态', width: '128px' },
  { key: 'updatedAt', label: '更新时间', width: '156px', align: 'right' }
]

function withQuery(path: string) {
  return { path, query: route.query }
}

async function verifyBackendHealth() {
  checkingHealth.value = true
  try {
    await api.get('/health')
    useToast().success('后端健康检查正常')
  } catch {
    // Interceptor already notified and logged diagnostic context.
  } finally {
    checkingHealth.value = false
  }
}
</script>

<template>
  <div class="ds-stack">
    <PageHeader
      title="发布与服务治理概览"
      description="集中追踪多环境发布进度、金丝雀观测窗口与变更审计状态。"
    >
      <template #actions>
        <button type="button" class="ds-btn" :disabled="checkingHealth" @click="verifyBackendHealth">
          <UiIcon name="refresh" :size="15" />
          <span>{{ checkingHealth ? '检查中…' : '检查服务健康' }}</span>
        </button>
        <RouterLink :to="withQuery('/create')" class="ds-btn ds-btn-primary">
          <UiIcon name="plus" :size="15" />
          <span>新建发布单</span>
        </RouterLink>
      </template>
    </PageHeader>

    <section class="ds-stat-grid" aria-label="关键运行指标">
      <StatCard
        label="发布成功率"
        :value="releases.stats.successRate"
        delta="近 7 日稳定"
        trend="up"
        hint="统计范围内所有非归档发布单"
      />
      <StatCard
        label="活跃发布单"
        :value="releases.stats.totalActive"
        delta="3 套环境"
        trend="neutral"
        hint="包含生产、金丝雀与预发通道"
      />
      <StatCard
        label="待人工审批"
        :value="releases.stats.pendingApprovals"
        :delta="releases.stats.pendingApprovals > 0 ? '需值班确认' : '已清零'"
        :trend="releases.stats.pendingApprovals > 0 ? 'down' : 'up'"
        hint="生产环境默认执行双人复核"
      />
      <StatCard
        label="回滚与异常"
        :value="releases.stats.attentionCount"
        delta="已隔离影响"
        trend="neutral"
        hint="点击进入详情核查回滚记录"
      />
    </section>

    <div class="ds-two-col">
      <section class="ds-stack" aria-labelledby="recent-releases-heading">
        <div class="ds-section-bar">
          <h2 id="recent-releases-heading" class="ds-section-title">最近发布动态</h2>
          <RouterLink :to="withQuery('/releases')" class="ds-section-link">查看全部发布单</RouterLink>
        </div>
        <DataTable :columns="COLUMNS" :rows="recentRows">
          <template #cell-id="{ row }">
            <RouterLink :to="withQuery(`/releases/${row.id}`)" class="ds-mono ds-id-link">{{ row.id }}</RouterLink>
          </template>
          <template #cell-service="{ row }">
            <div class="ds-service-cell">
              <strong>{{ row.service }}</strong>
              <span class="ds-mono ds-version-chip">{{ row.version }}</span>
            </div>
          </template>
          <template #cell-environment="{ row }">
            <span class="ds-muted-text">{{ ENVIRONMENT_LABELS[row.environment] }}</span>
          </template>
          <template #cell-status="{ row }">
            <StatusTag :label="STATUS_META[row.status].label" :tone="STATUS_META[row.status].tone" />
          </template>
          <template #cell-updatedAt="{ row }">
            <span class="ds-mono ds-muted-text">{{ row.updatedAt }}</span>
          </template>
        </DataTable>
      </section>

      <aside class="ds-panel ds-panel-accented ds-env-panel" aria-labelledby="env-dist-heading">
        <div>
          <h2 id="env-dist-heading" class="ds-section-title">环境分布与门禁基线</h2>
          <p class="ds-panel-sub">数值与进度条同步展示各通道活跃变更占比。</p>
        </div>

        <ul class="ds-meter-list">
          <li v-for="item in envDistribution" :key="item.env" class="ds-meter-item">
            <div class="ds-meter-header">
              <span>{{ item.label }}</span>
              <span class="ds-tabular ds-muted-text">{{ item.count }} 单 ({{ item.percent }}%)</span>
            </div>
            <div class="ds-meter-track" role="progressbar" :aria-valuenow="item.percent" aria-valuemin="0" aria-valuemax="100" :aria-label="item.label">
              <div class="ds-meter-fill" :style="{ width: `${item.percent}%` }" />
            </div>
          </li>
        </ul>

        <div class="ds-policy-callout">
          <strong>当前门禁策略</strong>
          <p>
            生产发布至少需 <strong>{{ releases.savedSettings.productionApprovalCount }}</strong> 人审批，金丝雀观测窗口
            <strong>{{ releases.savedSettings.canaryObservationMinutes }} 分钟</strong>。
          </p>
          <RouterLink :to="withQuery('/settings')" class="ds-section-link">调整治理参数</RouterLink>
        </div>
      </aside>
    </div>
  </div>
</template>

<style scoped>
.ds-section-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.ds-section-title {
  margin: 0;
  font-size: var(--ds-font-size-h2);
  font-weight: 600;
}

.ds-section-link {
  font-size: var(--ds-font-size-sm);
  font-weight: 500;
}

.ds-id-link {
  font-weight: 600;
  white-space: nowrap;
}

.ds-service-cell {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  min-width: 170px;
}

.ds-version-chip {
  padding: 1px 6px;
  border-radius: var(--ds-radius-xs);
  background: var(--ds-bg-subtle);
  color: var(--ds-text-secondary);
  font-size: var(--ds-font-size-sm);
}

.ds-muted-text {
  color: var(--ds-text-muted);
  font-size: var(--ds-font-size-sm);
}

.ds-env-panel {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.ds-panel-sub {
  margin: 4px 0 0;
  color: var(--ds-text-muted);
  font-size: var(--ds-font-size-sm);
}

.ds-meter-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.ds-meter-item {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.ds-meter-header {
  display: flex;
  justify-content: space-between;
  font-size: var(--ds-font-size-sm);
  font-weight: 500;
}

.ds-meter-track {
  height: 8px;
  border-radius: var(--ds-radius-pill);
  background: var(--ds-bg-subtle);
  overflow: hidden;
}

.ds-meter-fill {
  height: 100%;
  background: var(--ds-accent);
  border-radius: var(--ds-radius-pill);
}

.ds-policy-callout {
  margin-top: auto;
  padding: 14px;
  border-radius: var(--ds-radius-sm);
  background: var(--ds-bg-subtle);
  border: 1px solid var(--ds-border-default);
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: var(--ds-font-size-sm);
}

.ds-policy-callout p {
  margin: 0;
  color: var(--ds-text-secondary);
}
</style>

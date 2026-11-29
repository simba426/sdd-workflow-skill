import { defineStore } from 'pinia'
import { computed, reactive, ref } from 'vue'

export type Environment = 'production' | 'staging' | 'canary'
export type ReleaseStatus = 'succeeded' | 'running' | 'pending_approval' | 'rolled_back' | 'failed'

export interface ReleaseStep {
  name: string
  status: 'done' | 'active' | 'waiting' | 'failed'
  duration: string
  detail: string
}

export interface ReleaseRecord {
  id: string
  service: string
  version: string
  environment: Environment
  status: ReleaseStatus
  owner: string
  team: string
  commitSha: string
  changeRef: string
  summary: string
  updatedAt: string
  archived: boolean
  steps: ReleaseStep[]
}

export interface ReleaseDraft {
  service: string
  version: string
  environment: Environment
  owner: string
  team: string
  changeRef: string
  summary: string
}

export interface GovernanceSettings {
  workspaceName: string
  productionApprovalCount: number
  canaryObservationMinutes: number
  webhookEndpoint: string
  freezeWindowEnabled: boolean
  auditRetentionDays: number
}

const INITIAL_RELEASES: ReleaseRecord[] = [
  {
    id: 'REL-2048',
    service: 'payment-settlement-api',
    version: 'v2.14.0',
    environment: 'production',
    status: 'succeeded',
    owner: '林知夏',
    team: '交易清结算组',
    commitSha: '9f41c8e',
    changeRef: 'CHG-412',
    summary: '支持跨币种对账批次幂等重试与异常单隔离',
    updatedAt: '2026-11-29 09:15',
    archived: false,
    steps: [
      { name: '契约与镜像签名校验', status: 'done', duration: '42s', detail: 'OpenAPI 契约与容器签名校验通过' },
      { name: '金丝雀 5% 流量观测', status: 'done', duration: '12m', detail: 'P99 延迟 68ms，错误率 0.00%' },
      { name: '生产全量滚动切换', status: 'done', duration: '4m 18s', detail: '12 个实例全部健康就绪' }
    ]
  },
  {
    id: 'REL-2047',
    service: 'identity-session-edge',
    version: 'v1.9.3',
    environment: 'canary',
    status: 'running',
    owner: '周牧野',
    team: '平台安全组',
    commitSha: '3b7d92a',
    changeRef: 'CHG-415',
    summary: '令牌刷新窗口缩短至 15 分钟并补充会话吊销审计事件',
    updatedAt: '2026-11-29 09:04',
    archived: false,
    steps: [
      { name: '契约与镜像签名校验', status: 'done', duration: '38s', detail: '全部安全基线扫描通过' },
      { name: '金丝雀 10% 流量观测', status: 'active', duration: '进行中 (8m)', detail: '当前观测无 5xx 响应，等待达到 15 分钟阈值' },
      { name: '生产全量滚动切换', status: 'waiting', duration: '待执行', detail: '金丝雀指标达标后自动推进' }
    ]
  },
  {
    id: 'REL-2046',
    service: 'catalog-indexer-worker',
    version: 'v3.4.1',
    environment: 'production',
    status: 'pending_approval',
    owner: '陈予安',
    team: '搜索与检索组',
    commitSha: '7c04e11',
    changeRef: 'CHG-409',
    summary: '增量索引队列批量合并窗口调优，降低写入放大',
    updatedAt: '2026-11-29 08:42',
    archived: false,
    steps: [
      { name: '契约与镜像签名校验', status: 'done', duration: '51s', detail: '影子流量比对一致' },
      { name: '生产变更审批确认', status: 'active', duration: '等待审批', detail: '需至少 2 位值班负责人确认' },
      { name: '生产全量滚动切换', status: 'waiting', duration: '待执行', detail: '审批通过后开始滚动更新' }
    ]
  },
  {
    id: 'REL-2045',
    service: 'notification-dispatcher',
    version: 'v1.12.0',
    environment: 'production',
    status: 'rolled_back',
    owner: '宋星河',
    team: '消息触达组',
    commitSha: 'e58a190',
    changeRef: 'CHG-404',
    summary: '新增企微与邮件双通道回执聚合投递',
    updatedAt: '2026-11-28 22:19',
    archived: false,
    steps: [
      { name: '契约与镜像签名校验', status: 'done', duration: '34s', detail: '构建产物摘要核验一致' },
      { name: '金丝雀 5% 流量观测', status: 'failed', duration: '6m 12s', detail: '上游 SMTP 连接池超时率升至 2.4%，已自动回滚至 v1.11.8' }
    ]
  },
  {
    id: 'REL-2044',
    service: 'billing-ledger-exporter',
    version: 'v2.3.2',
    environment: 'staging',
    status: 'succeeded',
    owner: '许清欢',
    team: '交易清结算组',
    commitSha: '4a90d73',
    changeRef: 'CHG-408',
    summary: '月度账单 CSV 流式导出内存占用上限收敛至 128MB',
    updatedAt: '2026-11-28 19:50',
    archived: false,
    steps: [
      { name: '预发压测与对账核验', status: 'done', duration: '9m 05s', detail: '100 万行账单导出峰值内存 94MB' }
    ]
  },
  {
    id: 'REL-2043',
    service: 'audit-trail-collector',
    version: 'v1.6.5',
    environment: 'staging',
    status: 'failed',
    owner: '陆景行',
    team: '平台安全组',
    commitSha: '19d4b2f',
    changeRef: 'CHG-402',
    summary: '补充对象存储归档分片 SHA-256 清单校验',
    updatedAt: '2026-11-28 17:30',
    archived: false,
    steps: [
      { name: '预发集成冒烟检查', status: 'failed', duration: '1m 44s', detail: '归档桶只读凭据缺少 ListBucket 权限 (requestId: req-98f2c1)' }
    ]
  },
  {
    id: 'REL-2042',
    service: 'tenant-quota-guard',
    version: 'v2.0.4',
    environment: 'production',
    status: 'succeeded',
    owner: '林知夏',
    team: '云原生底座组',
    commitSha: '61e9f04',
    changeRef: 'CHG-399',
    summary: '突发令牌桶限流阈值支持按租户等级热更新',
    updatedAt: '2026-11-28 15:12',
    archived: false,
    steps: [
      { name: '生产全量滚动切换', status: 'done', duration: '3m 48s', detail: '配置热加载耗时 < 150ms' }
    ]
  },
  {
    id: 'REL-2041',
    service: 'webhook-relay-gateway',
    version: 'v1.8.1',
    environment: 'canary',
    status: 'succeeded',
    owner: '宋星河',
    team: '消息触达组',
    commitSha: '82b1c07',
    changeRef: 'CHG-397',
    summary: '回调签名时间戳容忍窗口收敛至 300 秒',
    updatedAt: '2026-11-28 11:25',
    archived: false,
    steps: [
      { name: '金丝雀流量验证', status: 'done', duration: '15m', detail: '签名验签通过率 100%' }
    ]
  },
  {
    id: 'REL-2040',
    service: 'report-template-renderer',
    version: 'v1.4.9',
    environment: 'staging',
    status: 'succeeded',
    owner: '陈予安',
    team: '数据平台组',
    commitSha: 'd02f71c',
    changeRef: 'CHG-395',
    summary: '中英文双语 PDF 页眉字体子集化打包',
    updatedAt: '2026-11-27 18:05',
    archived: false,
    steps: [
      { name: '预发渲染比对', status: 'done', duration: '2m 20s', detail: '版式像素差异为 0' }
    ]
  },
  {
    id: 'REL-2039',
    service: 'metrics-ingestor-edge',
    version: 'v4.1.0',
    environment: 'production',
    status: 'succeeded',
    owner: '周牧野',
    team: '云原生底座组',
    commitSha: '54c8a31',
    changeRef: 'CHG-391',
    summary: 'OpenTelemetry 指标直方图分桶压缩传输',
    updatedAt: '2026-11-27 14:40',
    archived: false,
    steps: [
      { name: '生产全量滚动切换', status: 'done', duration: '5m 12s', detail: '入站带宽下降 31%' }
    ]
  }
]

const DEFAULT_SETTINGS: GovernanceSettings = {
  workspaceName: '核心服务交付工作台',
  productionApprovalCount: 2,
  canaryObservationMinutes: 15,
  webhookEndpoint: 'https://ops-hooks.example.internal/releases',
  freezeWindowEnabled: false,
  auditRetentionDays: 180
}

export const ENVIRONMENT_LABELS: Record<Environment, string> = {
  production: '生产环境',
  canary: '金丝雀',
  staging: '预发环境'
}

export const STATUS_META: Record<ReleaseStatus, { label: string, tone: 'success' | 'info' | 'warning' | 'danger' | 'neutral' }> = {
  succeeded: { label: '已生效', tone: 'success' },
  running: { label: '灰度观测中', tone: 'info' },
  pending_approval: { label: '待审批', tone: 'warning' },
  rolled_back: { label: '已回滚', tone: 'neutral' },
  failed: { label: '校验失败', tone: 'danger' }
}

export const useReleasesStore = defineStore('releases', () => {
  const records = ref<ReleaseRecord[]>(structuredClone(INITIAL_RELEASES))
  const savedSettings = ref<GovernanceSettings>({ ...DEFAULT_SETTINGS })
  const draftSettings = reactive<GovernanceSettings>({ ...DEFAULT_SETTINGS })

  const activeRecords = computed(() => records.value.filter(item => !item.archived))

  const stats = computed(() => {
    const active = activeRecords.value
    const succeeded = active.filter(item => item.status === 'succeeded').length
    const pending = active.filter(item => item.status === 'pending_approval').length
    const rollbacks = active.filter(item => item.status === 'rolled_back' || item.status === 'failed').length
    const rate = active.length ? ((succeeded / active.length) * 100).toFixed(1) : '100.0'
    return {
      totalActive: active.length,
      successRate: `${rate}%`,
      pendingApprovals: pending,
      attentionCount: rollbacks
    }
  })

  const settingsDirty = computed(() =>
    JSON.stringify(draftSettings) !== JSON.stringify(savedSettings.value)
  )

  function findById(id: string): ReleaseRecord | undefined {
    return records.value.find(item => item.id === id && !item.archived)
  }

  function createRelease(input: ReleaseDraft): ReleaseRecord {
    const nextNumber = 2049 + records.value.length - INITIAL_RELEASES.length
    const created: ReleaseRecord = {
      id: `REL-${nextNumber}`,
      service: input.service.trim(),
      version: input.version.trim(),
      environment: input.environment,
      status: input.environment === 'production' ? 'pending_approval' : 'running',
      owner: input.owner.trim(),
      team: input.team.trim(),
      commitSha: Math.random().toString(16).slice(2, 9),
      changeRef: input.changeRef.trim() || 'CHG-420',
      summary: input.summary.trim(),
      updatedAt: '2026-11-29 09:45',
      archived: false,
      steps: [
        { name: '契约与镜像签名校验', status: 'done', duration: '36s', detail: '制品摘要与依赖声明核验通过' },
        {
          name: input.environment === 'production' ? '生产变更审批确认' : '环境部署与健康探针',
          status: 'active',
          duration: '进行中',
          detail: input.environment === 'production' ? '等待值班负责人确认放行' : '正在滚动启动新实例'
        }
      ]
    }
    records.value = [created, ...records.value]
    return created
  }

  function updateRelease(id: string, patch: Partial<ReleaseDraft>): boolean {
    const target = findById(id)
    if (!target) return false
    records.value = records.value.map(item =>
      item.id === id
        ? {
            ...item,
            service: patch.service?.trim() || item.service,
            version: patch.version?.trim() || item.version,
            environment: patch.environment || item.environment,
            owner: patch.owner?.trim() || item.owner,
            team: patch.team?.trim() || item.team,
            changeRef: patch.changeRef?.trim() || item.changeRef,
            summary: patch.summary?.trim() || item.summary,
            updatedAt: '2026-11-29 09:48'
          }
        : item
    )
    return true
  }

  function archiveReleases(ids: readonly string[]): number {
    const idSet = new Set(ids)
    let count = 0
    records.value = records.value.map(item => {
      if (idSet.has(item.id) && !item.archived) {
        count += 1
        return { ...item, archived: true }
      }
      return item
    })
    return count
  }

  function rollbackRelease(id: string): boolean {
    const target = findById(id)
    if (!target || target.status === 'rolled_back') return false
    records.value = records.value.map(item =>
      item.id === id
        ? {
            ...item,
            status: 'rolled_back',
            updatedAt: '2026-11-29 09:50',
            steps: [
              ...item.steps,
              { name: '人工触发安全回滚', status: 'done', duration: '48s', detail: '流量已切回上一稳定版本并保留现场日志' }
            ]
          }
        : item
    )
    return true
  }

  function saveSettings() {
    savedSettings.value = { ...draftSettings }
  }

  function resetSettings() {
    Object.assign(draftSettings, savedSettings.value)
  }

  return {
    records,
    activeRecords,
    stats,
    savedSettings,
    draftSettings,
    settingsDirty,
    findById,
    createRelease,
    updateRelease,
    archiveReleases,
    rollbackRelease,
    saveSettings,
    resetSettings
  }
})

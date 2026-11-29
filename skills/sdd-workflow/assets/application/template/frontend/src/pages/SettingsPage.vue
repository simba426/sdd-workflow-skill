<script setup lang="ts">
import { useToast } from '../composables/useToast'
import { useReleasesStore } from '../stores/releases'
import PageHeader from '../components/PageHeader.vue'
import StatusTag from '../components/StatusTag.vue'

const releases = useReleasesStore()
const toast = useToast()

function save() {
  releases.saveSettings()
  toast.success('治理策略配置已保存')
}

function reset() {
  releases.resetSettings()
  toast.success('已还原为上次保存的配置')
}
</script>

<template>
  <div class="ds-stack">
    <PageHeader
      title="系统治理设置"
      description="配置工作空间名称、生产审批门槛、金丝雀观测时长与审计保留策略。"
    >
      <template #badge>
        <StatusTag
          :label="releases.settingsDirty ? '存在未保存修改' : '已同步'"
          :tone="releases.settingsDirty ? 'warning' : 'success'"
        />
      </template>
    </PageHeader>

    <form class="ds-panel ds-stack" @submit.prevent="save">
      <section class="ds-settings-section">
        <div class="ds-settings-lead">
          <h2 class="ds-settings-heading">基础与审批策略</h2>
          <p>控制生产环境变更放行所需的最小复核人数与灰度观测窗口。</p>
        </div>
        <div class="ds-settings-fields">
          <div class="ds-field">
            <label for="st-name" class="ds-field-label">工作空间显示名称</label>
            <input id="st-name" v-model="releases.draftSettings.workspaceName" type="text" class="ds-input" />
          </div>
          <div class="ds-field-pair">
            <div class="ds-field">
              <label for="st-quorum" class="ds-field-label">生产最小审批人数</label>
              <input
                id="st-quorum"
                v-model.number="releases.draftSettings.productionApprovalCount"
                type="number"
                min="1"
                max="5"
                class="ds-input ds-tabular"
              />
            </div>
            <div class="ds-field">
              <label for="st-canary" class="ds-field-label">金丝雀观测窗口（分钟）</label>
              <input
                id="st-canary"
                v-model.number="releases.draftSettings.canaryObservationMinutes"
                type="number"
                min="5"
                max="120"
                class="ds-input ds-tabular"
              />
            </div>
          </div>
        </div>
      </section>

      <section class="ds-settings-section">
        <div class="ds-settings-lead">
          <h2 class="ds-settings-heading">事件通知与封网保护</h2>
          <p>开启变更冻结窗口后，除紧急回滚外的生产发布将被拦截。</p>
        </div>
        <div class="ds-settings-fields">
          <div class="ds-field">
            <label for="st-webhook" class="ds-field-label">状态回调地址 (Webhook URL)</label>
            <input id="st-webhook" v-model="releases.draftSettings.webhookEndpoint" type="url" class="ds-input ds-mono" />
          </div>
          <div class="ds-field">
            <label for="st-retention" class="ds-field-label">审计证据保留天数</label>
            <input
              id="st-retention"
              v-model.number="releases.draftSettings.auditRetentionDays"
              type="number"
              min="30"
              max="3650"
              class="ds-input ds-tabular"
            />
          </div>
          <label class="ds-toggle-row" for="st-freeze">
            <input
              id="st-freeze"
              v-model="releases.draftSettings.freezeWindowEnabled"
              type="checkbox"
              class="ds-checkbox"
            />
            <span>启用大促/节假日生产变更冻结保护</span>
          </label>
        </div>
      </section>

      <div class="ds-settings-footer">
        <button type="button" class="ds-btn" :disabled="!releases.settingsDirty" @click="reset">放弃修改</button>
        <button type="submit" class="ds-btn ds-btn-primary" :disabled="!releases.settingsDirty">保存配置</button>
      </div>
    </form>
  </div>
</template>

<style scoped>
.ds-settings-section {
  display: grid;
  grid-template-columns: minmax(200px, 280px) minmax(0, 1fr);
  gap: 24px;
  padding-bottom: 20px;
  border-bottom: 1px solid var(--ds-border-default);
}

.ds-settings-lead h2 {
  margin: 0 0 6px;
  font-size: var(--ds-font-size-h2);
  font-weight: 600;
}

.ds-settings-lead p {
  margin: 0;
  color: var(--ds-text-muted);
  font-size: var(--ds-font-size-sm);
}

.ds-settings-fields {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.ds-field-pair {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
}

.ds-field {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.ds-field-label {
  font-size: var(--ds-font-size-sm);
  font-weight: 600;
}

.ds-toggle-row {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
  font-weight: 500;
}

.ds-checkbox {
  width: 16px;
  height: 16px;
  accent-color: var(--ds-accent);
}

.ds-settings-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}

@media (max-width: 768px) {
  .ds-settings-section,
  .ds-field-pair {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>

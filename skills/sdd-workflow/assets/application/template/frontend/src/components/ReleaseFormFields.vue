<script setup lang="ts">
import { ENVIRONMENT_LABELS, type Environment, type ReleaseDraft } from '../stores/releases'

const draft = defineModel<ReleaseDraft>('draft', { required: true })

const { errors = {} } = defineProps<{
  errors?: Partial<Record<keyof ReleaseDraft, string>>
}>()

const ENVIRONMENTS: Environment[] = ['canary', 'staging', 'production']

function updateField<K extends keyof ReleaseDraft>(key: K, value: ReleaseDraft[K]) {
  draft.value = { ...draft.value, [key]: value }
}
</script>

<template>
  <div class="ds-form-grid">
    <div class="ds-field">
      <label for="rf-service" class="ds-field-label">服务名称 <span class="ds-req">*</span></label>
      <input
        id="rf-service"
        :value="draft.service"
        type="text"
        class="ds-input"
        placeholder="例如：order-ledger-service"
        :aria-invalid="Boolean(errors.service)"
        @input="updateField('service', ($event.target as HTMLInputElement).value)"
      />
      <p v-if="errors.service" class="ds-field-error" role="alert">{{ errors.service }}</p>
      <p v-else class="ds-field-help">使用与容器镜像仓库一致的小写服务标识。</p>
    </div>

    <div class="ds-field-row">
      <div class="ds-field">
        <label for="rf-version" class="ds-field-label">目标版本 <span class="ds-req">*</span></label>
        <input
          id="rf-version"
          :value="draft.version"
          type="text"
          class="ds-input ds-mono"
          placeholder="v1.4.0"
          :aria-invalid="Boolean(errors.version)"
          @input="updateField('version', ($event.target as HTMLInputElement).value)"
        />
        <p v-if="errors.version" class="ds-field-error" role="alert">{{ errors.version }}</p>
      </div>

      <div class="ds-field">
        <label for="rf-env" class="ds-field-label">发布环境</label>
        <select
          id="rf-env"
          :value="draft.environment"
          class="ds-select"
          @change="updateField('environment', ($event.target as HTMLSelectElement).value as Environment)"
        >
          <option v-for="env in ENVIRONMENTS" :key="env" :value="env">
            {{ ENVIRONMENT_LABELS[env] }}
          </option>
        </select>
      </div>
    </div>

    <div class="ds-field-row">
      <div class="ds-field">
        <label for="rf-owner" class="ds-field-label">发布负责人 <span class="ds-req">*</span></label>
        <input
          id="rf-owner"
          :value="draft.owner"
          type="text"
          class="ds-input"
          placeholder="输入值班工程师姓名"
          :aria-invalid="Boolean(errors.owner)"
          @input="updateField('owner', ($event.target as HTMLInputElement).value)"
        />
        <p v-if="errors.owner" class="ds-field-error" role="alert">{{ errors.owner }}</p>
      </div>

      <div class="ds-field">
        <label for="rf-team" class="ds-field-label">归属团队</label>
        <input
          id="rf-team"
          :value="draft.team"
          type="text"
          class="ds-input"
          placeholder="例如：交易清结算组"
          @input="updateField('team', ($event.target as HTMLInputElement).value)"
        />
      </div>
    </div>

    <div class="ds-field">
      <label for="rf-chg" class="ds-field-label">关联变更单号</label>
      <input
        id="rf-chg"
        :value="draft.changeRef"
        type="text"
        class="ds-input ds-mono"
        placeholder="CHG-420"
        @input="updateField('changeRef', ($event.target as HTMLInputElement).value)"
      />
    </div>

    <div class="ds-field">
      <label for="rf-summary" class="ds-field-label">变更说明与影响面 <span class="ds-req">*</span></label>
      <textarea
        id="rf-summary"
        :value="draft.summary"
        class="ds-textarea"
        placeholder="简明描述本次上线的核心行为变化、回滚条件与观测指标"
        :aria-invalid="Boolean(errors.summary)"
        @input="updateField('summary', ($event.target as HTMLTextAreaElement).value)"
      />
      <p v-if="errors.summary" class="ds-field-error" role="alert">{{ errors.summary }}</p>
    </div>
  </div>
</template>

<style scoped>
.ds-form-grid {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.ds-field-row {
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
  color: var(--ds-text-primary);
}

.ds-req {
  color: var(--ds-danger-text);
}

.ds-field-help {
  margin: 0;
  font-size: var(--ds-font-size-sm);
  color: var(--ds-text-muted);
}

.ds-field-error {
  margin: 0;
  font-size: var(--ds-font-size-sm);
  color: var(--ds-danger-text);
  font-weight: 500;
}

@media (max-width: 640px) {
  .ds-field-row {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>

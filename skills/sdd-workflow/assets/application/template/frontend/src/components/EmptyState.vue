<script setup lang="ts">
import UiIcon, { type IconName } from './UiIcon.vue'

const { title, description, actionLabel, icon = 'inbox' } = defineProps<{
  title: string
  description: string
  actionLabel?: string
  icon?: IconName
}>()

const emit = defineEmits<{
  action: []
}>()
</script>

<template>
  <section class="ds-empty-state" role="status">
    <div class="ds-empty-icon">
      <UiIcon :name="icon" :size="22" />
    </div>
    <h3 class="ds-empty-title">{{ title }}</h3>
    <p class="ds-empty-description">{{ description }}</p>
    <div class="ds-empty-actions">
      <slot name="actions">
        <button v-if="actionLabel" type="button" class="ds-btn ds-btn-primary" @click="emit('action')">
          {{ actionLabel }}
        </button>
      </slot>
    </div>
  </section>
</template>

<style scoped>
.ds-empty-state {
  padding: 40px 20px;
  text-align: center;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
}

.ds-empty-icon {
  width: 44px;
  height: 44px;
  border-radius: var(--ds-radius-md);
  background: var(--ds-bg-subtle);
  color: var(--ds-text-secondary);
  border: 1px solid var(--ds-border-default);
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.ds-empty-title {
  margin: 4px 0 0;
  font-size: var(--ds-font-size-h2);
  font-weight: 600;
  color: var(--ds-text-primary);
}

.ds-empty-description {
  margin: 0;
  max-width: 46ch;
  color: var(--ds-text-muted);
}

.ds-empty-actions {
  margin-top: 6px;
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  justify-content: center;
}
</style>

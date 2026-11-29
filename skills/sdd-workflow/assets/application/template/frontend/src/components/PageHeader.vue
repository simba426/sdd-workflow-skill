<script setup lang="ts">
const { title, description, breadcrumb } = defineProps<{
  title: string
  description?: string
  breadcrumb?: string
}>()
</script>

<template>
  <header class="ds-page-header">
    <div class="ds-page-header-main">
      <p v-if="breadcrumb" class="ds-page-crumb">{{ breadcrumb }}</p>
      <div class="ds-page-title-row">
        <h1 class="ds-page-title">{{ title }}</h1>
        <slot name="badge" />
      </div>
      <p v-if="description" class="ds-page-description">{{ description }}</p>
    </div>
    <div v-if="$slots.actions" class="ds-page-actions">
      <slot name="actions" />
    </div>
  </header>
</template>

<style scoped>
.ds-page-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
}

.ds-page-header-main {
  display: flex;
  flex-direction: column;
  gap: 6px;
  min-width: 0;
}

.ds-page-crumb {
  margin: 0;
  font-size: var(--ds-font-size-sm);
  color: var(--ds-text-muted);
}

.ds-page-title-row {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.ds-page-title {
  margin: 0;
  font-size: var(--ds-font-size-h1);
  letter-spacing: var(--ds-heading-tracking);
  line-height: 1.25;
  font-weight: 650;
}

.ds-page-description {
  margin: 0;
  color: var(--ds-text-muted);
  max-width: 68ch;
}

.ds-page-actions {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}
</style>

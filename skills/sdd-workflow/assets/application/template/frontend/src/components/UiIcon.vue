<script setup lang="ts">
export type IconName =
  | 'dashboard'
  | 'list'
  | 'detail'
  | 'form'
  | 'settings'
  | 'states'
  | 'gallery'
  | 'search'
  | 'plus'
  | 'refresh'
  | 'check'
  | 'warning'
  | 'danger'
  | 'lock'
  | 'inbox'
  | 'menu'
  | 'close'
  | 'sun'
  | 'moon'
  | 'chevron-down'
  | 'chevron-right'
  | 'rollback'
  | 'edit'
  | 'archive'

const { name, size = 16 } = defineProps<{
  name: IconName
  size?: number
}>()
</script>

<template>
  <svg
    class="ds-icon"
    :width="size"
    :height="size"
    viewBox="0 0 20 20"
    fill="none"
    stroke="currentColor"
    stroke-width="1.7"
    stroke-linecap="round"
    stroke-linejoin="round"
    aria-hidden="true"
    focusable="false"
  >
    <template v-if="name === 'dashboard'">
      <rect x="2.5" y="2.5" width="6.5" height="6.5" rx="1.5" />
      <rect x="11" y="2.5" width="6.5" height="4.5" rx="1.5" />
      <rect x="11" y="9" width="6.5" height="8.5" rx="1.5" />
      <rect x="2.5" y="11" width="6.5" height="6.5" rx="1.5" />
    </template>
    <template v-else-if="name === 'list'">
      <path d="M6.5 5.5h11M6.5 10h11M6.5 14.5h11" />
      <circle cx="3.5" cy="5.5" r="1" fill="currentColor" />
      <circle cx="3.5" cy="10" r="1" fill="currentColor" />
      <circle cx="3.5" cy="14.5" r="1" fill="currentColor" />
    </template>
    <template v-else-if="name === 'detail'">
      <rect x="3" y="2.5" width="14" height="15" rx="2" />
      <path d="M6.5 6.5h7M6.5 10h7M6.5 13.5h4.5" />
    </template>
    <template v-else-if="name === 'form'">
      <path d="M12.5 3.5l4 4L7 17H3v-4L12.5 3.5z" />
      <path d="M10.5 5.5l4 4" />
    </template>
    <template v-else-if="name === 'settings'">
      <path d="M3 5.5h14M3 10h14M3 14.5h14" />
      <circle cx="7" cy="5.5" r="1.8" fill="var(--ds-bg-surface)" />
      <circle cx="13" cy="10" r="1.8" fill="var(--ds-bg-surface)" />
      <circle cx="8.5" cy="14.5" r="1.8" fill="var(--ds-bg-surface)" />
    </template>
    <template v-else-if="name === 'states'">
      <path d="M10 2.5l7.5 13.5H2.5L10 2.5z" />
      <path d="M10 8v3.5M10 14h.01" />
    </template>
    <template v-else-if="name === 'gallery'">
      <rect x="2.5" y="3" width="4.5" height="14" rx="1" />
      <rect x="7.75" y="3" width="4.5" height="14" rx="1" />
      <rect x="13" y="3" width="4.5" height="14" rx="1" />
    </template>
    <template v-else-if="name === 'search'">
      <circle cx="9" cy="9" r="5.5" />
      <path d="M13.2 13.2L17 17" />
    </template>
    <template v-else-if="name === 'plus'">
      <path d="M10 4v12M4 10h12" />
    </template>
    <template v-else-if="name === 'refresh'">
      <path d="M16.5 10a6.5 6.5 0 1 1-1.9-4.6" />
      <path d="M16.5 3.5v3.5H13" />
    </template>
    <template v-else-if="name === 'check'">
      <path d="M4 10.5l4 4L16 6" />
    </template>
    <template v-else-if="name === 'warning'">
      <circle cx="10" cy="10" r="7.5" />
      <path d="M10 6.5v4M10 13.5h.01" />
    </template>
    <template v-else-if="name === 'danger'">
      <circle cx="10" cy="10" r="7.5" />
      <path d="M7.5 7.5l5 5M12.5 7.5l-5 5" />
    </template>
    <template v-else-if="name === 'lock'">
      <rect x="4" y="9" width="12" height="8.5" rx="2" />
      <path d="M6.5 9V6.5a3.5 3.5 0 0 1 7 0V9" />
    </template>
    <template v-else-if="name === 'inbox'">
      <path d="M3 11.5L5.2 4h9.6L17 11.5V16a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1v-4.5z" />
      <path d="M3 11.5h4.2a2.8 2.8 0 0 0 5.6 0H17" />
    </template>
    <template v-else-if="name === 'menu'">
      <path d="M3 5.5h14M3 10h14M3 14.5h14" />
    </template>
    <template v-else-if="name === 'close'">
      <path d="M5 5l10 10M15 5L5 15" />
    </template>
    <template v-else-if="name === 'sun'">
      <circle cx="10" cy="10" r="3.5" />
      <path d="M10 2.5v2M10 15.5v2M2.5 10h2M15.5 10h2M4.7 4.7l1.4 1.4M13.9 13.9l1.4 1.4M15.3 4.7l-1.4 1.4M6.1 13.9l-1.4 1.4" />
    </template>
    <template v-else-if="name === 'moon'">
      <path d="M15.5 12.8A6.5 6.5 0 0 1 7.2 4.5a6.5 6.5 0 1 0 8.3 8.3z" />
    </template>
    <template v-else-if="name === 'chevron-down'">
      <path d="M5.5 7.5L10 12l4.5-4.5" />
    </template>
    <template v-else-if="name === 'chevron-right'">
      <path d="M7.5 5.5L12 10l-4.5 4.5" />
    </template>
    <template v-else-if="name === 'rollback'">
      <path d="M4 7.5h8.5a4 4 0 1 1 0 8H8" />
      <path d="M7 4.5L4 7.5l3 3" />
    </template>
    <template v-else-if="name === 'edit'">
      <path d="M13.5 3.5l3 3L7 16H4v-3l9.5-9.5z" />
    </template>
    <template v-else-if="name === 'archive'">
      <rect x="2.5" y="3.5" width="15" height="3.5" rx="1" />
      <path d="M4 7v9a1 1 0 0 0 1 1h10a1 1 0 0 0 1-1V7M8 11h4" />
    </template>
  </svg>
</template>

<style scoped>
.ds-icon {
  flex-shrink: 0;
  display: inline-block;
  vertical-align: middle;
}
</style>

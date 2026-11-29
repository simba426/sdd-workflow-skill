<script setup lang="ts">
import { watch } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { type ColorMode, type DesignDirection, useUiStore } from '../stores/ui'
import UiIcon from '../components/UiIcon.vue'

const route = useRoute()
const router = useRouter()
const ui = useUiStore()

const DIRECTIONS: { id: DesignDirection, label: string, defaultMode: ColorMode }[] = [
  { id: 'mono', label: 'Mono Console', defaultMode: 'dark' },
  { id: 'soft', label: 'Soft Workspace', defaultMode: 'light' },
  { id: 'vivid', label: 'Vivid Enterprise', defaultMode: 'light' }
]

watch(
  () => [route.query.direction, route.query.mode],
  ([qDir, qMode]) => {
    const dir: DesignDirection =
      qDir === 'mono' || qDir === 'soft' || qDir === 'vivid' ? qDir : ui.direction
    const fallbackMode: ColorMode = dir === 'mono' ? 'dark' : 'light'
    const mode: ColorMode =
      qMode === 'light' || qMode === 'dark' ? qMode : (typeof qDir === 'string' && !qMode ? fallbackMode : ui.colorMode)
    ui.applyAppearance(dir, mode)
  },
  { immediate: true }
)

function selectDirection(dir: DesignDirection) {
  const defaultMode: ColorMode = dir === 'mono' ? 'dark' : 'light'
  const targetPath = route.path === '/gallery' ? '/dashboard' : route.path
  ui.applyAppearance(dir, defaultMode)
  router.push({ path: targetPath, query: { ...route.query, direction: dir, mode: defaultMode } })
}

function toggleColorMode() {
  const nextMode: ColorMode = ui.colorMode === 'dark' ? 'light' : 'dark'
  ui.applyAppearance(ui.direction, nextMode)
  router.replace({ path: route.path, query: { ...route.query, direction: ui.direction, mode: nextMode } })
}
</script>

<template>
  <aside class="ds-preview-ribbon" aria-label="设计方向与亮暗模式预览栏">
    <div class="ds-preview-ribbon-inner">
      <RouterLink
        :to="{ path: '/gallery', query: { direction: ui.direction, mode: ui.colorMode } }"
        :class="['ds-ribbon-gallery-link', { 'is-active': route.path === '/gallery' }]"
      >
        <UiIcon name="gallery" :size="14" />
        <span>主题画廊</span>
      </RouterLink>

      <div class="ds-ribbon-group" role="group" aria-label="切换设计方向">
        <button
          v-for="item in DIRECTIONS"
          :key="item.id"
          type="button"
          :aria-pressed="ui.direction === item.id && route.path !== '/gallery'"
          :class="['ds-ribbon-chip', { 'is-active': ui.direction === item.id && route.path !== '/gallery' }]"
          @click="selectDirection(item.id)"
        >
          {{ item.label }}
        </button>
      </div>

      <button
        type="button"
        class="ds-ribbon-mode-btn"
        :aria-label="ui.colorMode === 'dark' ? '切换为亮色模式' : '切换为暗色模式'"
        @click="toggleColorMode"
      >
        <UiIcon :name="ui.colorMode === 'dark' ? 'sun' : 'moon'" :size="14" />
        <span>{{ ui.colorMode === 'dark' ? '暗色模式 · 切换亮色' : '亮色模式 · 切换暗色' }}</span>
      </button>
    </div>
  </aside>
</template>

<style scoped>
.ds-preview-ribbon {
  background: #0b0f19;
  color: #e2e8f0;
  border-bottom: 1px solid rgba(255, 255, 255, 0.14);
  font-size: 12.5px;
}

.ds-preview-ribbon-inner {
  max-width: 1360px;
  margin: 0 auto;
  padding: 6px 20px;
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}

.ds-ribbon-gallery-link {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 10px;
  border-radius: 5px;
  color: #f8fafc;
  background: rgba(255, 255, 255, 0.08);
  text-decoration: none;
  font-weight: 600;
}

.ds-ribbon-gallery-link.is-active,
.ds-ribbon-gallery-link:hover {
  background: #2563eb;
  color: #ffffff;
  text-decoration: none;
}

.ds-ribbon-group {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  flex-wrap: wrap;
}

.ds-ribbon-chip {
  padding: 4px 10px;
  border-radius: 5px;
  border: 1px solid rgba(255, 255, 255, 0.16);
  background: transparent;
  color: #cbd5e1;
  font-family: inherit;
  font-size: 12px;
  font-weight: 500;
  cursor: pointer;
}

.ds-ribbon-chip:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #ffffff;
}

.ds-ribbon-chip.is-active {
  background: #f8fafc;
  border-color: #f8fafc;
  color: #0f172a;
  font-weight: 600;
}

.ds-ribbon-mode-btn {
  margin-left: auto;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 10px;
  border-radius: 5px;
  border: 1px solid rgba(255, 255, 255, 0.2);
  background: rgba(255, 255, 255, 0.06);
  color: #f8fafc;
  font-family: inherit;
  font-size: 12px;
  cursor: pointer;
}

.ds-ribbon-mode-btn:hover {
  background: rgba(255, 255, 255, 0.14);
}
</style>

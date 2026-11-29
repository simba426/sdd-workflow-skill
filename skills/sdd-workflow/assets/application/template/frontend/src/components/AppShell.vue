<script setup lang="ts">
import { computed } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import { useUiStore } from '../stores/ui'
import UiIcon, { type IconName } from './UiIcon.vue'

export interface NavItem {
  label: string
  to: string
  icon: IconName
  group: 'delivery' | 'governance'
}

const { appName } = defineProps<{
  appName: string
}>()

const route = useRoute()
const ui = useUiStore()

const NAV_ITEMS: readonly NavItem[] = [
  { label: '概览仪表盘', to: '/', icon: 'dashboard', group: 'delivery' },
  { label: '发布列表', to: '/releases', icon: 'list', group: 'delivery' },
  { label: '发布详情', to: '/releases/REL-2048', icon: 'detail', group: 'delivery' },
  { label: '新建发布', to: '/create', icon: 'form', group: 'delivery' },
  { label: '系统设置', to: '/settings', icon: 'settings', group: 'governance' },
  { label: '状态规范', to: '/states', icon: 'states', group: 'governance' }
]

const NAV_GROUPS = [
  { id: 'delivery', title: '核心交付', items: NAV_ITEMS.filter(i => i.group === 'delivery') },
  { id: 'governance', title: '治理与规范', items: NAV_ITEMS.filter(i => i.group === 'governance') }
]

function isActive(target: string): boolean {
  if (target === '/') return route.path === '/' || route.path === '/dashboard'
  if (target === '/releases') return route.path === '/releases'
  if (target.startsWith('/releases/')) return route.path.startsWith('/releases/') && route.path !== '/releases'
  return route.path === target
}

const activeLabel = computed(() => {
  const matched = NAV_ITEMS.find(item => isActive(item.to))
  return matched ? matched.label : '工作台'
})

function linkWithQuery(target: string) {
  const preserved: Record<string, string> = {}
  if (typeof route.query.direction === 'string') preserved.direction = route.query.direction
  if (typeof route.query.mode === 'string') preserved.mode = route.query.mode
  return { path: target, query: preserved }
}
</script>

<template>
  <div :class="['ds-shell', `ds-shell-${ui.direction}`]">
    <a href="#main-content" class="ds-skip-link">跳至主内容</a>
    <slot name="banner" />

    <!-- Direction C: Vivid Enterprise — Horizontal Brand Masthead + Secondary Subnav -->
    <template v-if="ui.direction === 'vivid'">
      <header class="ds-vivid-masthead">
        <div class="ds-vivid-masthead-inner">
          <button
            type="button"
            class="ds-mobile-trigger ds-vivid-mobile-btn"
            aria-label="打开主导航菜单"
            :aria-expanded="ui.mobileDrawerOpen"
            aria-controls="mobile-nav-drawer"
            @click="ui.mobileDrawerOpen = true"
          >
            <UiIcon name="menu" :size="18" />
          </button>
          <RouterLink :to="linkWithQuery('/')" class="ds-brand ds-brand-vivid">
            <span class="ds-brand-mark" aria-hidden="true">S</span>
            <span class="ds-brand-name">{{ appName }}</span>
          </RouterLink>
          <nav class="ds-vivid-primary-nav" aria-label="主导航">
            <RouterLink
              v-for="item in NAV_ITEMS"
              :key="item.to"
              :to="linkWithQuery(item.to)"
              :class="['ds-vivid-link', { 'is-active': isActive(item.to) }]"
            >
              <UiIcon :name="item.icon" :size="15" />
              <span>{{ item.label }}</span>
            </RouterLink>
          </nav>
          <div class="ds-masthead-meta">
            <span class="ds-env-pill">PROD · CN-East</span>
          </div>
        </div>
      </header>
      <div class="ds-vivid-subbar">
        <div class="ds-vivid-subbar-inner">
          <span class="ds-subbar-crumb">服务治理中心 / <strong>{{ activeLabel }}</strong></span>
          <span class="ds-subbar-hint">统一组件契约 · 实时发布追溯</span>
        </div>
      </div>
      <main id="main-content" tabindex="-1" class="ds-vivid-main">
        <div class="ds-page-container">
          <slot />
        </div>
      </main>
    </template>

    <!-- Direction B: Soft Workspace — Collapsible Grouped Sidebar + Floating Rounded Sheet -->
    <template v-else-if="ui.direction === 'soft'">
      <div class="ds-soft-frame">
        <aside class="ds-soft-sidebar" aria-label="主导航">
          <div class="ds-soft-brand-row">
            <RouterLink :to="linkWithQuery('/')" class="ds-brand">
              <span class="ds-brand-mark" aria-hidden="true">S</span>
              <span class="ds-brand-name">{{ appName }}</span>
            </RouterLink>
          </div>
          <div v-for="group in NAV_GROUPS" :key="group.id" class="ds-soft-group">
            <button
              type="button"
              class="ds-soft-group-toggle"
              :aria-expanded="!ui.collapsedGroups.includes(group.id)"
              @click="ui.toggleGroup(group.id)"
            >
              <span>{{ group.title }}</span>
              <UiIcon :name="ui.collapsedGroups.includes(group.id) ? 'chevron-right' : 'chevron-down'" :size="14" />
            </button>
            <nav v-show="!ui.collapsedGroups.includes(group.id)" class="ds-soft-links" :aria-label="group.title">
              <RouterLink
                v-for="item in group.items"
                :key="item.to"
                :to="linkWithQuery(item.to)"
                :class="['ds-soft-link', { 'is-active': isActive(item.to) }]"
              >
                <UiIcon :name="item.icon" :size="16" />
                <span>{{ item.label }}</span>
              </RouterLink>
            </nav>
          </div>
          <p class="ds-soft-footnote">安静留白 · 聚焦任务上下文</p>
        </aside>

        <div class="ds-soft-workspace">
          <header class="ds-soft-mobile-bar">
            <button
              type="button"
              class="ds-btn"
              aria-label="打开主导航菜单"
              :aria-expanded="ui.mobileDrawerOpen"
              aria-controls="mobile-nav-drawer"
              @click="ui.mobileDrawerOpen = true"
            >
              <UiIcon name="menu" :size="16" />
              <span>导航</span>
            </button>
            <strong class="ds-soft-mobile-title">{{ appName }}</strong>
          </header>
          <main id="main-content" tabindex="-1" class="ds-soft-sheet">
            <div class="ds-page-container">
              <slot />
            </div>
          </main>
        </div>
      </div>
    </template>

    <!-- Direction A: Mono Console — 60px Icon Rail + 48px Command Topbar -->
    <template v-else>
      <div class="ds-mono-frame">
        <aside class="ds-mono-rail" aria-label="主导航">
          <RouterLink :to="linkWithQuery('/')" class="ds-mono-logo" :aria-label="appName" :title="appName">
            <span class="ds-brand-mark">M</span>
          </RouterLink>
          <nav class="ds-mono-nav" aria-label="工作区视图">
            <RouterLink
              v-for="item in NAV_ITEMS"
              :key="item.to"
              :to="linkWithQuery(item.to)"
              :class="['ds-mono-link', { 'is-active': isActive(item.to) }]"
              :aria-label="item.label"
              :title="item.label"
            >
              <UiIcon :name="item.icon" :size="17" />
            </RouterLink>
          </nav>
        </aside>

        <div class="ds-mono-column">
          <header class="ds-mono-topbar">
            <button
              type="button"
              class="ds-btn ds-btn-ghost ds-mobile-trigger"
              aria-label="打开主导航菜单"
              :aria-expanded="ui.mobileDrawerOpen"
              aria-controls="mobile-nav-drawer"
              @click="ui.mobileDrawerOpen = true"
            >
              <UiIcon name="menu" :size="16" />
            </button>
            <div class="ds-mono-crumb">
              <span class="ds-mono-workspace">{{ appName }}</span>
              <span class="ds-mono-sep" aria-hidden="true">/</span>
              <strong class="ds-mono-current">{{ activeLabel }}</strong>
            </div>
            <div class="ds-mono-meta">
              <RouterLink :to="linkWithQuery('/releases')" class="ds-mono-cmd">
                <UiIcon name="search" :size="13" />
                <span>检索发布单</span>
                <kbd class="ds-kbd ds-mono">/</kbd>
              </RouterLink>
            </div>
          </header>
          <main id="main-content" tabindex="-1" class="ds-mono-main">
            <div class="ds-page-container">
              <slot />
            </div>
          </main>
        </div>
      </div>
    </template>

    <!-- Shared Accessible Mobile Navigation Drawer -->
    <el-drawer
      id="mobile-nav-drawer"
      v-model="ui.mobileDrawerOpen"
      direction="ltr"
      size="268px"
      :title="appName"
    >
      <nav class="ds-drawer-nav" aria-label="移动端主导航">
        <RouterLink
          v-for="item in NAV_ITEMS"
          :key="item.to"
          :to="linkWithQuery(item.to)"
          :class="['ds-drawer-link', { 'is-active': isActive(item.to) }]"
          @click="ui.closeMobileDrawer()"
        >
          <UiIcon :name="item.icon" :size="16" />
          <span>{{ item.label }}</span>
        </RouterLink>
      </nav>
    </el-drawer>
  </div>
</template>

<style scoped>
.ds-shell {
  min-height: 100vh;
  background: var(--ds-bg-canvas);
  color: var(--ds-text-primary);
  display: flex;
  flex-direction: column;
}

.ds-page-container {
  width: 100%;
  max-width: 1360px;
  margin: 0 auto;
}

.ds-brand {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  color: inherit;
  font-weight: 650;
  text-decoration: none;
}

.ds-brand:hover {
  text-decoration: none;
}

.ds-brand-mark {
  width: 28px;
  height: 28px;
  border-radius: var(--ds-radius-xs);
  background: var(--ds-accent);
  color: var(--ds-on-accent);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 13px;
  font-weight: 700;
}

.ds-mobile-trigger {
  display: none;
}

/* Vivid Enterprise Layout */
.ds-vivid-masthead {
  background: var(--ds-bg-masthead);
  color: var(--ds-text-masthead);
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.ds-vivid-masthead-inner {
  max-width: 1360px;
  margin: 0 auto;
  min-height: var(--ds-topbar-height);
  padding: 0 var(--ds-page-padding);
  display: flex;
  align-items: center;
  gap: 24px;
}

.ds-brand-vivid {
  color: var(--ds-text-masthead);
}

.ds-vivid-primary-nav {
  display: flex;
  align-items: center;
  gap: 4px;
  flex-wrap: wrap;
}

.ds-vivid-link {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 7px 12px;
  border-radius: var(--ds-radius-sm);
  color: rgba(248, 250, 252, 0.78);
  font-size: var(--ds-font-size-sm);
  font-weight: 500;
  text-decoration: none;
}

.ds-vivid-link:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #ffffff;
  text-decoration: none;
}

.ds-vivid-link.is-active {
  background: var(--ds-accent);
  color: var(--ds-on-accent);
}

.ds-masthead-meta {
  margin-left: auto;
}

.ds-env-pill {
  font-size: 12px;
  padding: 3px 9px;
  border-radius: var(--ds-radius-pill);
  background: rgba(255, 255, 255, 0.12);
  color: #f8fafc;
  font-family: var(--ds-font-mono);
}

.ds-vivid-subbar {
  background: var(--ds-bg-surface);
  border-bottom: 1px solid var(--ds-border-default);
}

.ds-vivid-subbar-inner {
  max-width: 1360px;
  margin: 0 auto;
  padding: 9px var(--ds-page-padding);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  font-size: var(--ds-font-size-sm);
  color: var(--ds-text-muted);
}

.ds-subbar-crumb strong {
  color: var(--ds-text-primary);
}

.ds-vivid-main {
  flex: 1;
  padding: var(--ds-page-padding);
}

/* Soft Workspace Layout */
.ds-soft-frame {
  flex: 1;
  display: flex;
  min-height: 100vh;
}

.ds-soft-sidebar {
  width: var(--ds-sidebar-width, 248px);
  flex-shrink: 0;
  padding: 24px 16px;
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.ds-soft-brand-row {
  padding: 0 8px 6px;
}

.ds-soft-group {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.ds-soft-group-toggle {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 4px 10px;
  border: 0;
  background: transparent;
  color: var(--ds-text-muted);
  font-size: var(--ds-font-size-sm);
  font-weight: 600;
  cursor: pointer;
  border-radius: var(--ds-radius-xs);
}

.ds-soft-group-toggle:hover {
  color: var(--ds-text-primary);
  background: var(--ds-bg-hover);
}

.ds-soft-links {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.ds-soft-link {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 9px 12px;
  border-radius: var(--ds-radius-sm);
  color: var(--ds-text-secondary);
  font-weight: 500;
  text-decoration: none;
}

.ds-soft-link:hover {
  background: var(--ds-bg-hover);
  color: var(--ds-text-primary);
  text-decoration: none;
}

.ds-soft-link.is-active {
  background: var(--ds-accent-soft);
  color: var(--ds-accent-text);
  font-weight: 600;
}

.ds-soft-footnote {
  margin: auto 0 0;
  padding: 10px 12px;
  font-size: var(--ds-font-size-sm);
  color: var(--ds-text-muted);
}

.ds-soft-workspace {
  flex: 1;
  min-width: 0;
  padding: 14px 14px 14px 0;
  display: flex;
  flex-direction: column;
}

.ds-soft-mobile-bar {
  display: none;
}

.ds-soft-sheet {
  flex: 1;
  background: var(--ds-bg-surface);
  border: 1px solid var(--ds-border-default);
  border-radius: var(--ds-radius-lg);
  box-shadow: var(--ds-shadow-sm);
  padding: var(--ds-page-padding);
}

/* Mono Console Layout */
.ds-mono-frame {
  flex: 1;
  display: flex;
  min-height: 100vh;
}

.ds-mono-rail {
  width: var(--ds-rail-width, 60px);
  flex-shrink: 0;
  background: var(--ds-bg-masthead);
  border-right: 1px solid var(--ds-border-default);
  padding: 12px 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 14px;
}

.ds-mono-logo {
  display: inline-flex;
  text-decoration: none;
}

.ds-mono-nav {
  display: flex;
  flex-direction: column;
  gap: 6px;
  width: 100%;
  align-items: center;
}

.ds-mono-link {
  width: 38px;
  height: 38px;
  border-radius: var(--ds-radius-sm);
  color: var(--ds-text-muted);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  position: relative;
}

.ds-mono-link:hover {
  background: var(--ds-bg-hover);
  color: var(--ds-text-primary);
}

.ds-mono-link.is-active {
  background: var(--ds-accent-soft);
  color: var(--ds-accent-text);
}

.ds-mono-link.is-active::before {
  content: "";
  position: absolute;
  left: -11px;
  top: 8px;
  bottom: 8px;
  width: 3px;
  border-radius: 2px;
  background: var(--ds-accent);
}

.ds-mono-column {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
}

.ds-mono-topbar {
  min-height: var(--ds-topbar-height);
  padding: 0 var(--ds-page-padding);
  border-bottom: 1px solid var(--ds-border-default);
  background: var(--ds-bg-surface);
  display: flex;
  align-items: center;
  gap: 12px;
}

.ds-mono-crumb {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: var(--ds-font-size-base);
}

.ds-mono-workspace,
.ds-mono-sep {
  color: var(--ds-text-muted);
}

.ds-mono-meta {
  margin-left: auto;
}

.ds-mono-cmd {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 4px 10px;
  border: 1px solid var(--ds-border-default);
  border-radius: var(--ds-radius-sm);
  background: var(--ds-bg-subtle);
  color: var(--ds-text-muted);
  font-size: var(--ds-font-size-sm);
  text-decoration: none;
}

.ds-mono-cmd:hover {
  border-color: var(--ds-border-strong);
  color: var(--ds-text-primary);
  text-decoration: none;
}

.ds-kbd {
  padding: 0 5px;
  border: 1px solid var(--ds-border-default);
  border-radius: 3px;
  font-size: 11px;
  background: var(--ds-bg-surface);
}

.ds-mono-main {
  flex: 1;
  padding: var(--ds-page-padding);
}

/* Mobile Drawer Nav */
.ds-drawer-nav {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.ds-drawer-link {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 12px;
  border-radius: var(--ds-radius-sm);
  color: var(--ds-text-secondary);
  text-decoration: none;
  font-weight: 500;
}

.ds-drawer-link.is-active {
  background: var(--ds-accent-soft);
  color: var(--ds-accent-text);
  font-weight: 600;
}

@media (max-width: 768px) {
  .ds-mobile-trigger {
    display: inline-flex;
  }
  .ds-vivid-mobile-btn {
    background: rgba(255, 255, 255, 0.12);
    border: 1px solid rgba(255, 255, 255, 0.2);
    color: #ffffff;
    width: 36px;
    height: 36px;
    border-radius: var(--ds-radius-sm);
    align-items: center;
    justify-content: center;
    cursor: pointer;
  }
  .ds-vivid-primary-nav,
  .ds-subbar-hint,
  .ds-soft-sidebar,
  .ds-mono-rail,
  .ds-mono-cmd span {
    display: none;
  }
  .ds-soft-workspace {
    padding: 0;
  }
  .ds-soft-mobile-bar {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 10px 16px;
    border-bottom: 1px solid var(--ds-border-default);
    background: var(--ds-bg-surface);
  }
  .ds-soft-sheet {
    border: 0;
    border-radius: 0;
    box-shadow: none;
  }
}
</style>

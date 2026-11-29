<script setup lang="ts">
import { useRouter } from 'vue-router'
import { type ColorMode, type DesignDirection, useUiStore } from '../stores/ui'
import UiIcon from '../components/UiIcon.vue'

const router = useRouter()
const ui = useUiStore()

interface DirectionCard {
  id: DesignDirection
  name: string
  subtitle: string
  reference: string
  defaultMode: ColorMode
  shellSummary: string
  geometrySummary: string
  swatches: { label: string, hex: string }[]
}

const CARDS: readonly DirectionCard[] = [
  {
    id: 'mono',
    name: 'Mono Console · 极简命令台',
    subtitle: '暗色优先 · 窄图标栏与命令顶栏 · 1px 发丝边框 · 高密度数据流',
    reference: '设计参考：Linear / Vercel Dashboard',
    defaultMode: 'dark',
    shellSummary: '60px 左侧图标轨道 + 48px 路径顶栏，最大化横向信息密度',
    geometrySummary: '6px 锐利圆角 · 零阴影平面分层 · 36px 紧凑行高 · 等宽数值对齐',
    swatches: [
      { label: 'Canvas', hex: '#090A0D' },
      { label: 'Surface', hex: '#111318' },
      { label: 'Border', hex: '#262B38' },
      { label: 'Accent', hex: '#5865F2' }
    ]
  },
  {
    id: 'soft',
    name: 'Soft Workspace · 柔和工作台',
    subtitle: '暖石底色与云杉绿强调 · 可折叠分组侧栏 · 悬浮大圆角内嵌画布',
    reference: '设计参考：Notion / Arc / Apple Settings',
    defaultMode: 'light',
    shellSummary: '248px 可折叠分组侧栏 + 18px 圆角内嵌白板画布',
    geometrySummary: '14px 柔和圆角 · 环境柔光阴影 · 52px 舒展行高 · 胶囊状态标签',
    swatches: [
      { label: 'Canvas', hex: '#F5F5F2' },
      { label: 'Surface', hex: '#FFFFFF' },
      { label: 'Subtle', hex: '#ECECE7' },
      { label: 'Accent', hex: '#1D6B50' }
    ]
  },
  {
    id: 'vivid',
    name: 'Vivid Enterprise · 品牌企业台',
    subtitle: '深海蓝顶部品牌主导航 + 页内次级上下文栏 · 斑马纹企业报表',
    reference: '设计参考：Stripe Dashboard / Ant Design Pro',
    defaultMode: 'light',
    shellSummary: '56px 顶部主导航栏 + 次级路径栏，无常驻侧栏遮挡宽表',
    geometrySummary: '8px 规整圆角 · 顶部强调色条 · 44px 适中密度 · 表格交替斑马纹',
    swatches: [
      { label: 'Masthead', hex: '#0F172A' },
      { label: 'Canvas', hex: '#F3F6FB' },
      { label: 'Surface', hex: '#FFFFFF' },
      { label: 'Accent', hex: '#1D4ED8' }
    ]
  }
]

const SAMPLE_PAGES = [
  { label: '概览仪表盘', path: '/dashboard' },
  { label: '发布列表', path: '/releases' },
  { label: '发布详情', path: '/releases/REL-2048' },
  { label: '新建发布', path: '/create' },
  { label: '系统设置', path: '/settings' },
  { label: '状态规范', path: '/states' }
]

function openPreview(direction: DesignDirection, mode: ColorMode, path = '/dashboard') {
  ui.applyAppearance(direction, mode)
  router.push({ path, query: { direction, mode } })
}
</script>

<template>
  <main id="main-content" class="ds-gallery-page">
    <div class="ds-gallery-container">
      <header class="ds-gallery-hero">
        <span class="ds-gallery-tag">SDD Starter Design System · Preview Only</span>
        <h1 class="ds-gallery-title">三套结构化设计方向画廊</h1>
        <p class="ds-gallery-lead">
          三套方向共享同一组 14 个 Vue 3 组件与三层语义 Token，但在导航骨架、圆角几何、阴影层级与表格密度上形成清晰区分。选择任一方向确认后，正式生成的应用仅保留所选方向的纯净代码。
        </p>
      </header>

      <section class="ds-gallery-grid" aria-label="设计方向对比">
        <article v-for="card in CARDS" :key="card.id" class="ds-gallery-card">
          <!-- Structural Miniature Schematic -->
          <div :class="['ds-mini-preview', `ds-mini-${card.id}`]" aria-hidden="true">
            <template v-if="card.id === 'mono'">
              <div class="ds-mini-rail">
                <span class="ds-mini-dot is-accent" />
                <span class="ds-mini-dot" />
                <span class="ds-mini-dot" />
              </div>
              <div class="ds-mini-body">
                <div class="ds-mini-topbar" />
                <div class="ds-mini-ledger">
                  <span /><span /><span />
                </div>
                <div class="ds-mini-rows">
                  <span /><span /><span />
                </div>
              </div>
            </template>

            <template v-else-if="card.id === 'soft'">
              <div class="ds-mini-sidebar">
                <span class="ds-mini-pill is-accent" />
                <span class="ds-mini-pill" />
                <span class="ds-mini-pill" />
              </div>
              <div class="ds-mini-sheet">
                <div class="ds-mini-cards">
                  <span /><span />
                </div>
                <div class="ds-mini-rows is-airy">
                  <span /><span />
                </div>
              </div>
            </template>

            <template v-else>
              <div class="ds-mini-vivid-wrap">
                <div class="ds-mini-masthead">
                  <span class="ds-mini-tab is-accent" />
                  <span class="ds-mini-tab" />
                  <span class="ds-mini-tab" />
                </div>
                <div class="ds-mini-subnav" />
                <div class="ds-mini-vivid-content">
                  <div class="ds-mini-cards">
                    <span class="has-top-bar" /><span class="has-top-bar" />
                  </div>
                  <div class="ds-mini-rows is-striped">
                    <span /><span /><span />
                  </div>
                </div>
              </div>
            </template>
          </div>

          <div class="ds-gallery-card-body">
            <p class="ds-gallery-ref">{{ card.reference }}</p>
            <h2 class="ds-gallery-card-title">{{ card.name }}</h2>
            <p class="ds-gallery-card-sub">{{ card.subtitle }}</p>

            <dl class="ds-gallery-specs">
              <div>
                <dt>导航骨架</dt>
                <dd>{{ card.shellSummary }}</dd>
              </div>
              <div>
                <dt>视觉几何</dt>
                <dd>{{ card.geometrySummary }}</dd>
              </div>
            </dl>

            <div class="ds-swatch-row" aria-label="核心色板">
              <div v-for="swatch in card.swatches" :key="swatch.label" class="ds-swatch-item">
                <span class="ds-swatch-color" :style="{ backgroundColor: swatch.hex }" />
                <span class="ds-swatch-meta">
                  <strong>{{ swatch.label }}</strong>
                  <code>{{ swatch.hex }}</code>
                </span>
              </div>
            </div>

            <div class="ds-gallery-cta-row">
              <button
                type="button"
                class="ds-btn ds-btn-primary"
                @click="openPreview(card.id, card.defaultMode)"
              >
                进入默认模式 ({{ card.defaultMode === 'dark' ? '暗色' : '亮色' }})
              </button>
              <button
                type="button"
                class="ds-btn"
                @click="openPreview(card.id, card.defaultMode === 'dark' ? 'light' : 'dark')"
              >
                <UiIcon :name="card.defaultMode === 'dark' ? 'sun' : 'moon'" :size="14" />
                <span>预览{{ card.defaultMode === 'dark' ? '亮色' : '暗色' }}</span>
              </button>
            </div>

            <div class="ds-gallery-page-links">
              <span class="ds-links-label">直达示例页：</span>
              <button
                v-for="pg in SAMPLE_PAGES"
                :key="pg.path"
                type="button"
                class="ds-page-jump"
                @click="openPreview(card.id, card.defaultMode, pg.path)"
              >
                {{ pg.label }}
              </button>
            </div>
          </div>
        </article>
      </section>
    </div>
  </main>
</template>

<style scoped>
.ds-gallery-page {
  min-height: calc(100vh - 38px);
  background: var(--ds-bg-canvas);
  color: var(--ds-text-primary);
  padding: 36px 24px 56px;
}

.ds-gallery-container {
  max-width: 1360px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 28px;
}

.ds-gallery-hero {
  display: flex;
  flex-direction: column;
  gap: 10px;
  max-width: 78ch;
}

.ds-gallery-tag {
  align-self: flex-start;
  padding: 3px 10px;
  border-radius: var(--ds-radius-pill);
  background: var(--ds-accent-soft);
  color: var(--ds-accent-text);
  font-size: 12px;
  font-weight: 600;
}

.ds-gallery-title {
  margin: 0;
  font-size: 30px;
  letter-spacing: -0.025em;
  line-height: 1.2;
}

.ds-gallery-lead {
  margin: 0;
  color: var(--ds-text-secondary);
  line-height: 1.65;
}

.ds-gallery-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 20px;
}

.ds-gallery-card {
  background: var(--ds-bg-surface);
  border: 1px solid var(--ds-border-default);
  border-radius: var(--ds-radius-md);
  box-shadow: var(--ds-shadow-sm);
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.ds-mini-preview {
  height: 158px;
  border-bottom: 1px solid var(--ds-border-default);
  display: flex;
  overflow: hidden;
}

/* Miniature A: Mono */
.ds-mini-mono {
  background: #090a0d;
}
.ds-mini-rail {
  width: 34px;
  border-right: 1px solid #262b38;
  padding: 10px 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 7px;
}
.ds-mini-dot {
  width: 14px;
  height: 14px;
  border-radius: 4px;
  background: #1e222b;
}
.ds-mini-dot.is-accent {
  background: #5865f2;
}
.ds-mini-body {
  flex: 1;
  display: flex;
  flex-direction: column;
}
.ds-mini-topbar {
  height: 22px;
  border-bottom: 1px solid #262b38;
  background: #111318;
}
.ds-mini-ledger {
  margin: 10px 12px 6px;
  height: 30px;
  border: 1px solid #262b38;
  border-radius: 4px;
  background: #111318;
  display: grid;
  grid-template-columns: repeat(3, 1fr);
}
.ds-mini-ledger span + span {
  border-left: 1px solid #262b38;
}
.ds-mini-rows {
  margin: 4px 12px;
  display: flex;
  flex-direction: column;
  gap: 5px;
}
.ds-mini-rows span {
  height: 12px;
  border-radius: 3px;
  background: #171a21;
  border: 1px solid #232733;
}

/* Miniature B: Soft */
.ds-mini-soft {
  background: #f5f5f2;
  padding: 10px;
  gap: 10px;
}
.ds-mini-sidebar {
  width: 68px;
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding-top: 4px;
}
.ds-mini-pill {
  height: 12px;
  border-radius: 999px;
  background: #e2e2dc;
}
.ds-mini-pill.is-accent {
  background: #1d6b50;
}
.ds-mini-sheet {
  flex: 1;
  background: #ffffff;
  border: 1px solid #e2e2dc;
  border-radius: 12px;
  padding: 10px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.ds-mini-cards {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 8px;
}
.ds-mini-cards span {
  height: 32px;
  border-radius: 8px;
  background: #f5f5f2;
  border: 1px solid #e2e2dc;
}
.ds-mini-rows.is-airy {
  margin: 0;
  gap: 7px;
}
.ds-mini-rows.is-airy span {
  height: 16px;
  border-radius: 8px;
  background: #f8f8f5;
  border: 1px solid #ecece7;
}

/* Miniature C: Vivid */
.ds-mini-vivid {
  background: #f3f6fb;
}
.ds-mini-vivid-wrap {
  flex: 1;
  display: flex;
  flex-direction: column;
}
.ds-mini-masthead {
  height: 26px;
  background: #0f172a;
  padding: 0 12px;
  display: flex;
  align-items: center;
  gap: 6px;
}
.ds-mini-tab {
  width: 28px;
  height: 10px;
  border-radius: 3px;
  background: rgba(255, 255, 255, 0.2);
}
.ds-mini-tab.is-accent {
  background: #2563eb;
}
.ds-mini-subnav {
  height: 14px;
  background: #ffffff;
  border-bottom: 1px solid #d8e0ee;
}
.ds-mini-vivid-content {
  padding: 9px 12px;
  display: flex;
  flex-direction: column;
  gap: 7px;
}
.ds-mini-cards span.has-top-bar {
  height: 28px;
  border-radius: 5px;
  background: #ffffff;
  border: 1px solid #d8e0ee;
  border-top: 3px solid #1d4ed8;
}
.ds-mini-rows.is-striped {
  margin: 0;
  gap: 3px;
}
.ds-mini-rows.is-striped span {
  height: 11px;
  background: #ffffff;
  border: 1px solid #e2e8f0;
}
.ds-mini-rows.is-striped span:nth-child(2) {
  background: #eaf1ff;
}

.ds-gallery-card-body {
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 14px;
  flex: 1;
}

.ds-gallery-ref {
  margin: 0;
  font-size: 12px;
  color: var(--ds-text-muted);
  font-weight: 500;
}

.ds-gallery-card-title {
  margin: -6px 0 0;
  font-size: 18px;
  font-weight: 650;
}

.ds-gallery-card-sub {
  margin: -6px 0 0;
  color: var(--ds-text-secondary);
  font-size: var(--ds-font-size-sm);
}

.ds-gallery-specs {
  margin: 0;
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 12px;
  border-radius: var(--ds-radius-sm);
  background: var(--ds-bg-subtle);
  font-size: 12.5px;
}

.ds-gallery-specs div {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.ds-gallery-specs dt {
  color: var(--ds-text-muted);
  font-weight: 600;
}

.ds-gallery-specs dd {
  margin: 0;
  color: var(--ds-text-primary);
}

.ds-swatch-row {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 8px;
}

.ds-swatch-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.ds-swatch-color {
  width: 22px;
  height: 22px;
  border-radius: 5px;
  border: 1px solid var(--ds-border-strong);
  flex-shrink: 0;
}

.ds-swatch-meta {
  display: flex;
  flex-direction: column;
  line-height: 1.2;
  font-size: 11.5px;
}

.ds-swatch-meta code {
  color: var(--ds-text-muted);
  font-family: var(--ds-font-mono);
}

.ds-gallery-cta-row {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.ds-gallery-page-links {
  margin-top: auto;
  padding-top: 12px;
  border-top: 1px solid var(--ds-border-default);
  display: flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
}

.ds-links-label {
  font-size: 12px;
  color: var(--ds-text-muted);
}

.ds-page-jump {
  padding: 2px 8px;
  border-radius: var(--ds-radius-xs);
  border: 1px solid var(--ds-border-default);
  background: transparent;
  color: var(--ds-accent-text);
  font-family: inherit;
  font-size: 12px;
  cursor: pointer;
}

.ds-page-jump:hover {
  background: var(--ds-accent-soft);
}

@media (max-width: 1080px) {
  .ds-gallery-grid {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>

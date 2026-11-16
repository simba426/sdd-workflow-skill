<script setup lang="ts">
import { useUiStore } from './stores/ui'
const ui = useUiStore()
</script>

<template>
  <div class="app-shell">
    <header class="app-header">
      <el-button class="menu-toggle" aria-label="切换导航" :aria-expanded="ui.navigationOpen" @click="ui.navigationOpen = !ui.navigationOpen">菜单</el-button>
      <strong>__APP_NAME__</strong>
      __PREVIEW_LINKS__
      <span class="header-description">项目工作台</span>
    </header>
    <div class="app-body">
      <aside v-if="ui.navigationOpen" class="sidebar" aria-label="主导航">
        <p class="nav-label">工作空间</p>
        <RouterLink to="/" class="nav-item" @click="ui.closeOnMobile()">项目列表</RouterLink>
        <p class="sidebar-note">统一组件 · 清晰反馈</p>
      </aside>
      <main id="main-content"><RouterView /></main>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useRoute } from 'vue-router'
import AppShell from './components/AppShell.vue'
__PREVIEW_APP_IMPORTS__

const route = useRoute()
</script>

<template>
  <template v-if="route.meta.standaloneGallery">
    __PREVIEW_RIBBON__
    <RouterView />
  </template>
  <AppShell v-else app-name="__APP_NAME__">
    <template #banner>
      __PREVIEW_RIBBON__
    </template>
    <RouterView />
  </AppShell>
</template>

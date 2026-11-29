import { defineStore } from 'pinia'
import { ref, shallowRef } from 'vue'

export type DesignDirection = 'mono' | 'soft' | 'vivid'
export type ColorMode = 'light' | 'dark' | 'auto'

function readDirection(): DesignDirection {
  const raw = globalThis.document?.documentElement.dataset.direction
  return raw === 'mono' || raw === 'soft' || raw === 'vivid' ? raw : 'vivid'
}

function readColorMode(): ColorMode {
  const raw = globalThis.document?.documentElement.dataset.colorMode
  return raw === 'light' || raw === 'dark' || raw === 'auto' ? raw : 'light'
}

export const useUiStore = defineStore('ui', () => {
  const mobileDrawerOpen = shallowRef(false)
  const direction = shallowRef<DesignDirection>(readDirection())
  const colorMode = shallowRef<ColorMode>(readColorMode())
  const collapsedGroups = ref<string[]>([])

  function syncFromDom() {
    direction.value = readDirection()
    colorMode.value = readColorMode()
  }

  function applyAppearance(nextDirection: DesignDirection, nextMode: ColorMode) {
    direction.value = nextDirection
    colorMode.value = nextMode
    if (globalThis.document) {
      document.documentElement.dataset.direction = nextDirection
      document.documentElement.dataset.colorMode = nextMode
    }
  }

  function toggleGroup(groupId: string) {
    if (collapsedGroups.value.includes(groupId)) {
      collapsedGroups.value = collapsedGroups.value.filter(id => id !== groupId)
    } else {
      collapsedGroups.value = [...collapsedGroups.value, groupId]
    }
  }

  function closeMobileDrawer() {
    mobileDrawerOpen.value = false
  }

  return {
    mobileDrawerOpen,
    direction,
    colorMode,
    collapsedGroups,
    syncFromDom,
    applyAppearance,
    toggleGroup,
    closeMobileDrawer
  }
})

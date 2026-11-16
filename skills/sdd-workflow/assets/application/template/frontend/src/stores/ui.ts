import { defineStore } from 'pinia'

export const useUiStore = defineStore('ui', {
  state: () => ({ navigationOpen: true }),
  actions: {
    closeOnMobile() {
      if (window.innerWidth < 700) this.navigationOpen = false
    }
  }
})

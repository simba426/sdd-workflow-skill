import 'element-plus/dist/index.css'
import './theme.css'
import './style.css'
__PREVIEW_MAIN_IMPORTS__
import { createApp } from 'vue'
import { createPinia } from 'pinia'
import ElementPlus from 'element-plus'
import zhCn from 'element-plus/es/locale/lang/zh-cn'
import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'
import App from './App.vue'
import DashboardPage from './pages/DashboardPage.vue'
import ReleaseListPage from './pages/ReleaseListPage.vue'
import ReleaseDetailPage from './pages/ReleaseDetailPage.vue'
import ReleaseFormPage from './pages/ReleaseFormPage.vue'
import SettingsPage from './pages/SettingsPage.vue'
import StatesPage from './pages/StatesPage.vue'
import { ApiError } from './api/client'
import { useToast } from './composables/useToast'

const routes: RouteRecordRaw[] = [
  __PREVIEW_ROUTES__
  { path: '/', component: DashboardPage },
  { path: '/dashboard', component: DashboardPage },
  { path: '/releases', component: ReleaseListPage },
  { path: '/releases/:id', component: ReleaseDetailPage },
  { path: '/create', component: ReleaseFormPage },
  { path: '/settings', component: SettingsPage },
  { path: '/states', component: StatesPage }
]

const app = createApp(App)
app.use(createPinia())
app.use(ElementPlus, { locale: zhCn })
app.use(createRouter({ history: createWebHistory(), routes }))

function reportRuntimeError(error: unknown, context: string) {
  if (error instanceof ApiError) return // The request interceptor already handled this error.
  console.error(context, error instanceof Error ? error.stack : 'Non-Error rejection',
    error instanceof Error && error.cause instanceof Error ? error.cause.stack : undefined)
  useToast().error('操作发生错误，请重试')
}
app.config.errorHandler = (error, _instance, info) => reportRuntimeError(error, `Vue runtime failure: ${info}`)
window.addEventListener('unhandledrejection', event => {
  reportRuntimeError(event.reason, 'Unhandled Promise rejection')
})
app.mount('#app')

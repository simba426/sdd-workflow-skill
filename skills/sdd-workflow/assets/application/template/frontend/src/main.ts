import 'element-plus/dist/index.css'
import './theme.css'
import './style.css'
__PREVIEW_SETUP__
import { createApp } from 'vue'
import { createPinia } from 'pinia'
import ElementPlus from 'element-plus'
import zhCn from 'element-plus/es/locale/lang/zh-cn'
import { createRouter, createWebHistory } from 'vue-router'
import App from './App.vue'
import DemoPage from './pages/DemoPage.vue'
import { useToast } from './composables/useToast'

const app = createApp(App)
app.use(createPinia())
app.use(ElementPlus, { locale: zhCn })
app.use(createRouter({ history: createWebHistory(), routes: [{ path: '/', component: DemoPage }] }))
function reportRuntimeError(error: unknown, context: string) {
  console.error(context, error instanceof Error ? error.stack : 'Non-Error rejection',
    error instanceof Error && error.cause instanceof Error ? error.cause.stack : undefined)
  useToast().error('操作发生错误，请重试')
}
app.config.errorHandler = (error, _instance, info) => reportRuntimeError(error, `Vue runtime failure: ${info}`)
window.addEventListener('unhandledrejection', event => {
  reportRuntimeError(event.reason, 'Unhandled Promise rejection')
})
app.mount('#app')

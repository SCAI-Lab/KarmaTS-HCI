import { createApp } from 'vue'
import ElementPlus from 'element-plus'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'

import 'element-plus/dist/index.css'


import App from './App.vue'

// Comprehensive ResizeObserver error suppression
// This error is benign and commonly occurs with visualization libraries
const debounce = (callback, delay) => {
  let tid
  return function (...args) {
    const ctx = self
    tid && clearTimeout(tid)
    tid = setTimeout(() => {
      callback.apply(ctx, args)
    }, delay)
  }
}

// Wrap ResizeObserver to debounce and catch errors
const _ResizeObserver = window.ResizeObserver
window.ResizeObserver = class ResizeObserver extends _ResizeObserver {
  constructor(callback) {
    callback = debounce(callback, 50)
    super(callback)
  }
}

// Also catch via error event
window.addEventListener('error', e => {
  if (e.message && (
    e.message.includes('ResizeObserver') ||
    e.message === 'ResizeObserver loop completed with undelivered notifications.' ||
    e.message === 'ResizeObserver loop limit exceeded'
  )) {
    e.stopImmediatePropagation()
    e.stopPropagation()
    e.preventDefault()
    return false
  }
})

const app = createApp(App)

app.use(ElementPlus)

for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
  app.component(key, component)
}
app.mount('#app')
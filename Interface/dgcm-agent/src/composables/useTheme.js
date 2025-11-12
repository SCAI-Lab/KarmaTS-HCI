import { ref, computed, watch } from 'vue'
import { themes, getTheme } from '../themes/themes'

const currentThemeId = ref(localStorage.getItem('karmats-theme') || 'default')
const currentTheme = computed(() => getTheme(currentThemeId.value))

/**
 * Theme management composable
 * Provides reactive theme state and methods to change themes
 */
export function useTheme() {
  /**
   * Apply theme to CSS variables and document
   */
  function applyTheme(theme) {
    if (!theme) theme = currentTheme.value
    
    // Apply CSS variables
    const root = document.documentElement
    root.style.setProperty('--theme-primary', theme.colors.primary)
    root.style.setProperty('--theme-primary-light', theme.colors.primaryLight)
    root.style.setProperty('--theme-primary-dark', theme.colors.primaryDark)
    root.style.setProperty('--theme-primary-lighter', theme.colors.primaryLighter)
    root.style.setProperty('--theme-primary-lightest', theme.colors.primaryLightest)
    root.style.setProperty('--theme-header-from', theme.colors.header.from)
    root.style.setProperty('--theme-header-to', theme.colors.header.to)
    root.style.setProperty('--theme-header-shadow', theme.colors.header.shadow)
    root.style.setProperty('--theme-panel-from', theme.colors.panel.from)
    root.style.setProperty('--theme-panel-to', theme.colors.panel.to)
    root.style.setProperty('--theme-bg-from', theme.colors.background.from)
    root.style.setProperty('--theme-bg-to', theme.colors.background.to)
    root.style.setProperty('--theme-text-primary', theme.colors.text.primary)
    root.style.setProperty('--theme-text-secondary', theme.colors.text.secondary)
    root.style.setProperty('--theme-text-muted', theme.colors.text.muted)
    root.style.setProperty('--theme-border', theme.colors.border)
    root.style.setProperty('--theme-sidebar-active', theme.colors.sidebar.active)
    root.style.setProperty('--theme-sidebar-active-border', theme.colors.sidebar.activeBorder)
    root.style.setProperty('--theme-sidebar-active-text', theme.colors.sidebar.activeText)
    
    // Apply Element Plus theme
    root.style.setProperty('--el-color-primary', theme.colors.primary)
    root.style.setProperty('--el-color-primary-light-3', theme.colors.primaryLight)
    root.style.setProperty('--el-color-primary-light-5', theme.colors.primaryLighter)
    root.style.setProperty('--el-color-primary-light-7', theme.colors.primaryLighter)
    root.style.setProperty('--el-color-primary-light-8', theme.colors.primaryLightest)
    root.style.setProperty('--el-color-primary-light-9', theme.colors.primaryLightest)
    root.style.setProperty('--el-color-primary-dark-2', theme.colors.primaryDark)
    
    // Apply to app element
    const app = document.getElementById('app')
    if (app) {
      app.style.setProperty('--theme-bg-gradient', 
        `linear-gradient(135deg, ${theme.colors.background.from} 0%, ${theme.colors.background.to} 100%)`)
    }
  }
  
  /**
   * Set theme by ID
   */
  function setTheme(themeId) {
    if (!themes[themeId]) {
      console.warn(`Theme "${themeId}" not found, using default`)
      themeId = 'default'
    }
    
    currentThemeId.value = themeId
    localStorage.setItem('karmats-theme', themeId)
    applyTheme(getTheme(themeId))
  }
  
  /**
   * Initialize theme on mount
   */
  function initTheme() {
    applyTheme(currentTheme.value)
  }
  
  // Watch for theme changes
  watch(currentThemeId, (newId) => {
    setTheme(newId)
  }, { immediate: false })
  
  return {
    currentThemeId,
    currentTheme,
    setTheme,
    initTheme,
    applyTheme,
    themes: Object.values(themes)
  }
}


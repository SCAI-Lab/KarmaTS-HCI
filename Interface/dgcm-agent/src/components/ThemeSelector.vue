<template>
  <el-dropdown trigger="click" @command="handleThemeChange" placement="bottom-end">
    <el-button circle :icon="Brush" class="theme-selector-btn" />
    <template #dropdown>
      <el-dropdown-menu class="theme-menu">
        <el-dropdown-item 
          v-for="theme in themes" 
          :key="theme.id"
          :command="theme.id"
          :class="{ 'is-active': currentThemeId === theme.id }"
        >
          <div class="theme-item">
            <div class="theme-preview" :style="{ background: `linear-gradient(135deg, ${theme.colors.panel.from} 0%, ${theme.colors.panel.to} 100%)` }"></div>
            <span>{{ theme.name }}</span>
            <el-icon v-if="currentThemeId === theme.id" class="check-icon"><Check /></el-icon>
          </div>
        </el-dropdown-item>
      </el-dropdown-menu>
    </template>
  </el-dropdown>
</template>

<script>
import { Brush, Check } from '@element-plus/icons-vue'
import { useTheme } from '../composables/useTheme'

export default {
  name: 'ThemeSelector',
  components: {
    Check
  },
  setup() {
    const { currentThemeId, setTheme, themes } = useTheme()
    
    function handleThemeChange(themeId) {
      setTheme(themeId)
    }
    
    return {
      Brush,
      Check,
      currentThemeId,
      themes,
      handleThemeChange
    }
  }
}
</script>

<style scoped>
.theme-selector-btn {
  background: rgba(255, 255, 255, 0.2);
  border: 1px solid rgba(255, 255, 255, 0.3);
  color: white;
  transition: all 0.3s ease;
}

.theme-selector-btn:hover {
  background: rgba(255, 255, 255, 0.3);
  border-color: rgba(255, 255, 255, 0.5);
  transform: scale(1.05);
}

:deep(.theme-menu) {
  min-width: 200px;
  padding: 8px;
}

:deep(.theme-menu .el-dropdown-menu__item) {
  padding: 8px 12px;
  border-radius: 8px;
  margin: 2px 0;
}

:deep(.theme-menu .el-dropdown-menu__item.is-active) {
  background: var(--theme-primary-lightest, #FFF7ED);
  color: var(--theme-primary-dark, #EA580C);
}

.theme-item {
  display: flex;
  align-items: center;
  gap: 12px;
  width: 100%;
}

.theme-preview {
  width: 24px;
  height: 24px;
  border-radius: 6px;
  flex-shrink: 0;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.check-icon {
  margin-left: auto;
  color: var(--theme-primary, #F97316);
  font-size: 16px;
}
</style>


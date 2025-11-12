const { defineConfig } = require('@vue/cli-service')
module.exports = defineConfig({
  transpileDependencies: [],
  devServer: {
    port: 3000,
    client: {
      overlay: {
        errors: true,
        warnings: false,
        runtimeErrors: (error) => {
          // Ignore ResizeObserver errors
          if (error?.message?.includes('ResizeObserver')) {
            return false
          }
          return true
        }
      }
    }
  }
})
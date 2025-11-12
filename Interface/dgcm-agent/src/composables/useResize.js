import { ref, onMounted, onUnmounted } from 'vue'

/**
 * Resize handler composable
 * Provides functionality to resize panels by dragging
 */
export function useResize(options = {}) {
  const {
    storageKey = null,
    minSize = 200,
    maxSize = null,
    direction = 'horizontal', // 'horizontal' or 'vertical'
    onResize = null
  } = options

  const isResizing = ref(false)
  const startPos = ref(0)
  const startSize = ref(0)

  // Load saved size from localStorage
  const savedSize = ref(null)
  if (storageKey) {
    const saved = localStorage.getItem(storageKey)
    if (saved) {
      savedSize.value = parseFloat(saved)
    }
  }

  function handleMouseDown(e) {
    isResizing.value = true
    startPos.value = direction === 'horizontal' ? e.clientX : e.clientY
    document.addEventListener('mousemove', handleMouseMove)
    document.addEventListener('mouseup', handleMouseUp)
    e.preventDefault()
  }

  function handleMouseMove(e) {
    if (!isResizing.value) return

    const currentPos = direction === 'horizontal' ? e.clientX : e.clientY
    const delta = currentPos - startPos.value
    let newSize = startSize.value + delta

    // Apply constraints
    if (newSize < minSize) newSize = minSize
    if (maxSize && newSize > maxSize) newSize = maxSize

    // Call callback if provided
    if (onResize) {
      onResize(newSize)
    }

    // Save to localStorage if key provided
    if (storageKey) {
      localStorage.setItem(storageKey, newSize.toString())
    }
  }

  function handleMouseUp() {
    isResizing.value = false
    document.removeEventListener('mousemove', handleMouseMove)
    document.removeEventListener('mouseup', handleMouseUp)
  }

  function setStartSize(size) {
    startSize.value = size
  }

  onUnmounted(() => {
    document.removeEventListener('mousemove', handleMouseMove)
    document.removeEventListener('mouseup', handleMouseUp)
  })

  return {
    isResizing,
    savedSize,
    handleMouseDown,
    setStartSize
  }
}


import { ref, computed } from 'vue'

// Global reactive sidebar state
const isCollapsed = ref(false)

export function useSidebar() {
  const sidebarWidth = computed(() => isCollapsed.value ? 68 : 244)

  function toggle() {
    isCollapsed.value = !isCollapsed.value
  }

  function collapse() {
    isCollapsed.value = true
  }

  function expand() {
    isCollapsed.value = false
  }

  return {
    isCollapsed,
    sidebarWidth,
    toggle,
    collapse,
    expand,
  }
}

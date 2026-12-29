export function useAutomationDesktop() {
  const wide = ref(false)
  let desktop: MediaQueryList | undefined

  function updateWidth() {
    wide.value = !!desktop?.matches
  }

  onMounted(() => {
    desktop = window.matchMedia('(min-width: 72rem)')
    updateWidth()
    desktop.addEventListener('change', updateWidth)
  })
  onBeforeUnmount(() => desktop?.removeEventListener('change', updateWidth))

  return wide
}

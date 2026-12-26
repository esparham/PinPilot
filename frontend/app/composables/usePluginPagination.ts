import type { Ref } from 'vue'

const pluginsPerPage = 12

export function usePluginPagination<T>(items: Readonly<Ref<readonly T[]>>, filters: Ref<string>[]) {
  const page = ref(1)
  const pages = computed(() => Math.max(1, Math.ceil(items.value.length / pluginsPerPage)))

  watch(filters, () => { page.value = 1 })
  watch(pages, (count) => { page.value = Math.min(page.value, count) })

  const pageItems = computed(() => {
    const start = (Math.min(page.value, pages.value) - 1) * pluginsPerPage
    return items.value.slice(start, start + pluginsPerPage)
  })

  return { page, pages, pageItems }
}

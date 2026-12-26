import { usePinpilot, type PluginSummary } from '~/composables/usePinpilot';

function pluginError(error: unknown, fallback: string): string {
  const failure = error as {
    data?: { detail?: string };
    message?: string;
  } | null;
  return failure?.data?.detail || failure?.message || fallback;
}

export function usePluginCatalog() {
  const { t } = useI18n();
  const route = useRoute();
  const router = useRouter();

  const store = usePinpilot();
  const { ask } = useAppConfirm();
  const busy = ref(false);
  const flash = ref('');
  const uploadRevision = ref(0);
  const selectedPlugin = ref<PluginSummary | null>(null);
  const pluginSearch = ref('');
  const origin = ref('all');
  const searchQuery = computed(() => pluginSearch.value.trim().toLowerCase());

  const pluginCategories = computed(() => [
    { id: 'hardware', label: t('hardwarePlugins') },
    { id: 'hardware_interfaces', label: t('hardwareInterfaces') },
    { id: 'data_sources', label: t('dataSources') },
  ]);
  const categoryOptions = computed(() => [
    { value: 'all', label: t('market.all') },
    ...pluginCategories.value.map(({ id, label }) => ({ value: id, label })),
  ]);
  const activeCategory = computed<string>({
    get: () =>
      pluginCategories.value.find(
        (category) => category.id === route.query.category,
      )?.id || 'all',
    set: (category) => {
      void router.replace({
        query: {
          ...route.query,
          category: category === 'all' ? undefined : category,
          origin: undefined,
        },
        hash: route.hash,
      });
    },
  });

  const filteredPlugins = computed(() => {
    const query = searchQuery.value;
    if (!query) return store.plugins;
    return store.plugins.filter((plugin: PluginSummary) =>
      [
        plugin.name,
        plugin.plugin_id,
        plugin.file,
        plugin.version,
        ...(plugin.devices || []).flatMap((device) => [
          device.name,
          device.kind,
          device.description,
          device.interface,
          device.direction,
          ...(device.pin_roles || []),
          ...[
            ...(device.options_schema || []).filter((field) => !field.hidden),
            ...(device.actions || []),
            ...(device.events || []),
            ...(device.outputs || []),
          ].flatMap((field) => [field.label, field.name]),
        ]),
      ].some((value) =>
        String(value || '')
          .toLowerCase()
          .includes(query),
      ),
    );
  });

  const matchingSections = computed(() => [
    { id: 'builtin', builtin: true, label: t('builtIn') },
    { id: 'installed', builtin: false, label: t('installedPluginPackages') },
  ].filter((section) => origin.value === 'all' || section.id === origin.value).map((section) => ({
    ...section,
    groups: pluginCategories.value
      .filter(({ id }) => activeCategory.value === 'all' || id === activeCategory.value)
      .map((category) => ({
        ...category,
        plugins: filteredPlugins.value.filter(
          (plugin) => plugin.group === category.id && plugin.builtin === section.builtin,
        ),
      }))
      .filter(({ plugins }) => plugins.length > 0),
  })));

  const matches = computed(() => matchingSections.value.flatMap(
    (section) => section.groups.flatMap((group) => group.plugins),
  ));
  const { page, pages, pageItems } = usePluginPagination(matches, [searchQuery, activeCategory, origin]);
  const pageIds = computed(() => new Set(pageItems.value.map((plugin) => plugin.plugin_id)));
  const sections = computed(() => matchingSections.value.map((section) => ({
    ...section,
    groups: section.groups.map((group) => ({
      ...group,
      plugins: group.plugins.filter((plugin) => pageIds.value.has(plugin.plugin_id)),
    })).filter((group) => group.plugins.length),
  })).filter((section) => section.groups.length));

  async function installPlugin(file: File) {
    busy.value = true;
    try {
      await store.installPackage(file);
      uploadRevision.value++;
      flash.value = t('pluginInstalled');
    } catch (error: unknown) {
      flash.value = pluginError(error, t('couldNotInstallThisPlugin'));
    } finally {
      busy.value = false;
      setTimeout(() => {
        flash.value = '';
      }, 3500);
    }
  }

  async function uninstallPlugin() {
    const plugin = selectedPlugin.value;
    if (
      !plugin ||
      !(await ask({
        title: t('uninstallValue', [plugin.name]),
        description: t('removeItsDevicesFirst'),
        action: t('uninstallPlugin'),
      }))
    )
      return;
    selectedPlugin.value = null;
    busy.value = true;
    try {
      await store.removePlugin(plugin.plugin_id);
    } catch (error: unknown) {
      flash.value = pluginError(error, t('couldNotUninstallThisPlugin'));
    } finally {
      busy.value = false;
      setTimeout(() => {
        flash.value = '';
      }, 3500);
    }
  }

  return {
    store,
    busy,
    flash,
    selectedPlugin,
    pluginSearch,
    origin,
    page,
    pages,
    activeCategory,
    categoryOptions,
    sections,
    uploadRevision,
    installPlugin,
    uninstallPlugin,
  };
}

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
  const searchQuery = computed(() => pluginSearch.value.trim().toLowerCase());

  const pluginCategories = computed(() => [
    { id: 'hardware', label: t('hardwarePlugins') },
    { id: 'hardware_interfaces', label: t('hardwareInterfaces') },
    { id: 'data_sources', label: t('dataSources') },
  ]);
  const pluginOrigins = computed(() => [
    { id: 'builtin', builtin: true, label: t('builtIn') },
    { id: 'third-party', builtin: false, label: t('market.external') },
  ]);
  function selectTabs(category: string, origin: string) {
    return router.replace({
      query: { ...route.query, category, origin },
      hash: route.hash,
    });
  }
  const activeCategory = computed<string>({
    get: () =>
      pluginCategories.value.find(
        (category) => category.id === route.query.category,
      )?.id || 'hardware',
    set: (category) => {
      void selectTabs(category, activeOrigin.value);
    },
  });
  const activeOrigin = computed<string>({
    get: () =>
      route.query.origin === 'third-party' ? 'third-party' : 'builtin',
    set: (origin) => {
      void selectTabs(activeCategory.value, origin);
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

  const groupedPlugins = computed(() =>
    pluginCategories.value.map((category) => {
      const plugins = filteredPlugins.value.filter(
        (plugin) => plugin.group === category.id,
      );
      const sections = pluginOrigins.value.map((origin) => ({
        ...origin,
        plugins: plugins.filter((plugin) => plugin.builtin === origin.builtin),
      }));
      return {
        ...category,
        count: plugins.length,
        sections,
      };
    }),
  );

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
    searchQuery,
    activeCategory,
    activeOrigin,
    filteredPlugins,
    groupedPlugins,
    uploadRevision,
    installPlugin,
    uninstallPlugin,
  };
}

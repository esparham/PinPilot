import { usePinpilot, type DeviceDefinition } from '~/composables/usePinpilot';

export function usePluginSearch(definitions: Ref<DeviceDefinition[]>) {
  const store = usePinpilot();
  const search = ref('');
  const query = computed(() => search.value.trim().toLowerCase());
  const matches = computed(() => {
    if (!query.value) return definitions.value;
    return definitions.value.filter((definition) => {
      const plugin = store.plugins.find((plugin) =>
        plugin.devices?.some(
          (device: DeviceDefinition) => device.kind === definition.kind,
        ),
      );
      return [
        definition.name,
        definition.kind,
        definition.description,
        definition.interface,
        plugin?.name,
        plugin?.plugin_id,
      ].some((value) => value?.toLowerCase().includes(query.value));
    });
  });

  return { search, matches };
}

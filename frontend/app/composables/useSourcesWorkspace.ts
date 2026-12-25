import {
  usePinpilot,
  usesDataSourcesPage,
  standaloneSources,
  type Device,
  type DeviceDefinition,
} from '~/composables/usePinpilot';
import { sourceCategory } from '~/utils/pinpilot/sources';

export function useSourcesWorkspace() {
  const { t } = useI18n();

  const store = usePinpilot();
  const { ask } = useAppConfirm();

  const pickerOpen = ref(false);
  const builderOpen = ref(false);
  const editing = ref<Device | null>(null);
  const builderKind = ref('');
  const builderKindName = ref('');
  const builderKindDescription = ref('');
  const builderDefinition = ref<DeviceDefinition | null>(null);

  const sourceDefinitions = computed(() =>
    (store.board?.devices || []).filter((definition) =>
      usesDataSourcesPage(definition),
    ),
  );
  const sources = computed(() => standaloneSources(store.devices, store.board));

  function openNew(definition: DeviceDefinition) {
    pickerOpen.value = false;
    editing.value = null;
    builderKind.value = definition.kind;
    builderKindName.value = definition.name;
    builderKindDescription.value = definition.description;
    builderDefinition.value = definition;
    builderOpen.value = true;
  }

  function openEdit(device: Device) {
    const definition = sourceDefinitions.value.find(
      (item) => item.kind === device.kind,
    );
    editing.value = device;
    builderKind.value = device.kind;
    builderKindName.value = definition?.name || device.kind;
    builderKindDescription.value = definition?.description || '';
    builderDefinition.value = definition || null;
    builderOpen.value = true;
  }

  function closeBuilder() {
    builderOpen.value = false;
    editing.value = null;
  }

  async function removeSource(device: Device) {
    if (
      !(await ask({
        title: t('removeValue', [device.name]),
        description: t('automationsUsingThisDataSourceWillStop'),
        action: t('removeDataSource'),
      }))
    )
      return;
    try {
      await store.deleteDevice(device.id);
    } catch (error: any) {
      store.error =
        error?.data?.detail || error?.message || t('couldNotRemoveThisSource');
    }
  }

  function sourceTag(kind: string) {
    return sourceCategory(
      sourceDefinitions.value.find((item) => item.kind === kind),
      kind,
    );
  }

  /** One-line summary of a source's configuration, whatever its plugin declares. */
  function configSummary(device: Device): string {
    if (device.options?.url) {
      try {
        const url = new URL(device.options.url);
        return url.origin + url.pathname;
      } catch {
        return '';
      }
    }
    const schema =
      sourceDefinitions.value.find((item) => item.kind === device.kind)
        ?.options_schema || [];
    const parts = schema
      .map((option: any) => {
        const value = device.options?.[option.name];
        if (
          option.hidden ||
          option.saved_credential ||
          option.multiline ||
          option.editor === 'javascript' ||
          option.type === 'secret' ||
          (value && typeof value === 'object' && !Array.isArray(value))
        )
          return null;
        if (
          value === undefined ||
          value === null ||
          value === '' ||
          value === option.default
        )
          return null;
        // A list reads as its entries, not as a comma-spliced array.
        const shown = Array.isArray(value) ? value.join(', ') : String(value);
        return `${option.label || option.name}: ${shown}`;
      })
      .filter(Boolean);
    return parts.slice(0, 2).join(' · ');
  }

  function workflowsUsing(deviceId: string) {
    return store.workflows.filter((workflow) =>
      workflow.draft.steps.some((step) => step.device_id === deviceId),
    ).length;
  }

  return {
    store,
    pickerOpen,
    builderOpen,
    editing,
    builderKind,
    builderKindName,
    builderKindDescription,
    builderDefinition,
    sourceDefinitions,
    sources,
    openNew,
    openEdit,
    closeBuilder,
    removeSource,
    sourceTag,
    configSummary,
    workflowsUsing,
  };
}

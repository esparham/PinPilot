import {
  standaloneSources,
  usePinpilot,
  usesDataSourcesPage,
} from '~/composables/usePinpilot';

export function useHomeFavorites() {
  const store = usePinpilot();
  const account = computed(() => store.user?.id || '');
  const saved = useState<{ account: string; ids: string[] | null }>(
    'home-favorites',
    () => ({ account: '', ids: null }),
  );
  const storageKey = () => `pinpilot.homeFavorites.${account.value}`;

  function load() {
    if (!account.value || saved.value.account === account.value) return;
    let ids: string[] | null = null;
    try {
      const value = JSON.parse(localStorage.getItem(storageKey()) || 'null');
      if (Array.isArray(value))
        ids = [
          ...new Set(
            value.filter((id): id is string => typeof id === 'string'),
          ),
        ];
    } catch {
      /* use initial favorites if storage is unavailable */
    }
    saved.value = { account: account.value, ids };
  }
  onMounted(() => watch(account, load, { immediate: true }));

  const favoriteIds = computed(() => {
    if (!account.value) return [];
    if (saved.value.account === account.value && saved.value.ids !== null)
      return saved.value.ids;
    const hardware = store.devices.filter(
      (device) => !usesDataSourcesPage(device, store.board),
    );
    return [...hardware, ...standaloneSources(store.devices, store.board)]
      .slice(0, 4)
      .map((device) => device.id);
  });

  function saveFavorites(ids: string[]) {
    if (!account.value) return;
    saved.value = { account: account.value, ids };
    try {
      localStorage.setItem(storageKey(), JSON.stringify(ids));
    } catch {
      /* keep the in-session selection */
    }
  }

  function toggleFavorite(id: string) {
    load();
    saveFavorites(
      favoriteIds.value.includes(id)
        ? favoriteIds.value.filter((item) => item !== id)
        : [...favoriteIds.value, id],
    );
  }

  return { favoriteIds, saveFavorites, toggleFavorite };
}

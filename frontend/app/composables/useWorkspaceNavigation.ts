export const workspaceLinks = [
  {
    id: 'overview',
    labelKey: 'overview',
    icon: 'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',
    to: '/overview',
  },
  {
    id: 'hardware',
    labelKey: 'hardware',
    icon: 'M6 6h12v12H6z M9 9h6v6H9z M9 3v3m6-3v3m-6 12v3m6-3v3M3 9h3m-3 6h3m12-6h3m-3 6h3',
    to: '/hardware',
  },
  {
    id: 'sources',
    labelKey: 'dataSources',
    icon: 'M4 8h16m-4-4 4 4-4 4m4 4H4m4-4-4 4 4 4',
    to: '/sources',
  },
  {
    id: 'history',
    labelKey: 'outputHistory',
    icon: 'M3 3v18h18M7 15l4-5 4 3 5-6',
    to: '/history',
  },
  {
    id: 'automations',
    labelKey: 'automations',
    icon: 'm13 2-9 12h7l-1 8 10-12h-7z',
    to: '/automations',
  },
  {
    id: 'plugins',
    labelKey: 'plugins',
    icon: 'M9 4a3 3 0 0 1 6 0h5v5a3 3 0 0 0 0 6v5h-5a3 3 0 0 0-6 0H4v-5a3 3 0 0 0 0-6V4z',
    to: '/plugins',
  },
  {
    id: 'settings',
    labelKey: 'settings',
    icon: 'M4 6h5m4 0h7M4 12h9m4 0h3M4 18h3m4 0h9M9 4v4m4 2v4m-6 2v4',
    to: '/settings',
  },
  {
    id: 'diagnostics',
    labelKey: 'diagnostics',
    icon: 'M6 3h9l4 4v14H5V3z M14 3v5h5M8 12h8m-8 4h8',
    to: '/diagnostics',
  },
  {
    id: 'help',
    labelKey: 'helpGuide.title',
    icon: 'M12 22a10 10 0 1 0 0-20 10 10 0 0 0 0 20zM9 9a3 3 0 1 1 4.3 2.7c-.8.4-1.3 1-1.3 2.3m0 3h.01',
    to: '/help',
  },
];

type NavigationPreferences = {
  order: string[];
  hidden: string[];
  home: string;
  showCounts: boolean;
};

function defaultNavigation(): NavigationPreferences {
  return {
    order: [],
    hidden: [],
    home: 'overview',
    showCounts: true,
  };
}

export function useWorkspaceNavigation() {
  const store = usePinpilot();
  const preferences = useState('workspace-navigation', defaultNavigation);
  const storageKey = () => `pinpilot.workspaceNavigation.${store.user?.id}`;
  const orderedLinks = computed(() =>
    [
      ...new Set([
        ...preferences.value.order,
        ...workspaceLinks.map((link) => link.id),
      ]),
    ].flatMap((id) => workspaceLinks.filter((link) => link.id === id)),
  );
  const homePath = computed(() =>
    preferences.value.home === 'overview'
      ? '/'
      : (workspaceLinks.find((link) => link.id === preferences.value.home)
          ?.to ?? '/'),
  );

  function savedLinkIds(value: unknown): string[] {
    return Array.isArray(value)
      ? value.filter((id) => workspaceLinks.some((link) => link.id === id))
      : [];
  }

  function loadNavigation() {
    try {
      const saved = JSON.parse(localStorage.getItem(storageKey()) ?? 'null');
      preferences.value = {
        order: savedLinkIds(saved?.order),
        hidden: savedLinkIds(saved?.hidden),
        home:
          workspaceLinks.find((link) => link.id === saved?.home)?.id ??
          'overview',
        showCounts: saved?.showCounts !== false,
      };
    } catch {
      preferences.value = defaultNavigation();
    }
  }

  function saveNavigation(changes: Partial<NavigationPreferences>) {
    preferences.value = { ...preferences.value, ...changes };
    try {
      localStorage.setItem(storageKey(), JSON.stringify(preferences.value));
    } catch {
      /* Keep the in-session preferences. */
    }
  }

  function resetNavigation() {
    saveNavigation(defaultNavigation());
  }

  return {
    preferences,
    orderedLinks,
    homePath,
    loadNavigation,
    saveNavigation,
    resetNavigation,
  };
}

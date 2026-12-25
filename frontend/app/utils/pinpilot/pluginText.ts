import type { PluginText, PluginTranslations } from '~/types/pinpilot';

type Translate = ReturnType<typeof useI18n>['t'];

/** Localize presentation metadata without traversing defaults or user payloads. */
export function localizePluginMetadata<T>(
  value: T,
  locale: string,
  translations?: PluginTranslations,
): T {
  if (Array.isArray(value))
    return value.map((item) =>
      localizePluginMetadata(item, locale, translations),
    ) as T;
  if (!value || typeof value !== 'object') return value;
  const textFields = [
    'label',
    'description',
    'help',
    'title',
    'confirm',
    'entry_label',
    'hint',
    'placeholder',
  ];
  // Status, controls, and pin UI retain their maps for later interpolation.
  const schemaFields = [
    'options',
    'options_schema',
    'outputs',
    'actions',
    'events',
    'parameters',
    'result',
    'payload',
    'fields',
    'items',
    'setup_help',
    'links',
    'terminals',
    'hardware_interface',
    'pins',
    'endpoints',
  ];
  return Object.fromEntries(
    Object.entries(value).map(([key, item]) => {
      if (
        textFields.includes(key) &&
        typeof item === 'string' &&
        translations
      ) {
        return [
          key,
          translations[locale]?.[item] ??
            translations[locale.split('-')[0]!]?.[item] ??
            translations.en?.[item] ??
            item,
        ];
      }
      if (
        (textFields.includes(key) || key === 'name') &&
        item &&
        typeof item === 'object' &&
        typeof item.en === 'string'
      ) {
        return [key, item[locale] ?? item[locale.split('-')[0]!] ?? item.en];
      }
      return [
        key,
        schemaFields.includes(key)
          ? localizePluginMetadata(item, locale, translations)
          : item,
      ];
    }),
  ) as T;
}

/** Render package-owned text, while accepting existing PinPilot translation keys. */
export function translatePluginText(
  t: Translate,
  text: PluginText,
  locale: string,
  values: unknown[] = [],
  plural?: number,
): string {
  const localized =
    typeof text === 'string'
      ? undefined
      : (text[locale] ?? text[locale.split('-')[0]!] ?? text.en ?? '');
  return t(typeof text === 'string' ? text : '', values, {
    default: localized ?? true,
    missingWarn: false,
    fallbackWarn: false,
    plural,
  });
}

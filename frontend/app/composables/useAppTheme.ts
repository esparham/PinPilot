export const themeOptions = [
  { value: 'emerald', labelKey: 'themeEmerald' },
  { value: 'daylight', labelKey: 'themeDaylight' },
  { value: 'ocean', labelKey: 'themeOcean' },
  { value: 'dusk', labelKey: 'themeDusk' },
];

export function useAppTheme() {
  return useState('app-theme', () => 'emerald');
}

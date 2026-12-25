import mark from '../../public/pinpilot.svg?raw';

export const accentOptions = [
  { value: 'theme', labelKey: 'accentTheme' },
  {
    value: 'green',
    labelKey: 'accentGreen',
    dark: '110 231 183',
    light: '0 107 81',
  },
  {
    value: 'blue',
    labelKey: 'accentBlue',
    dark: '125 190 255',
    light: '25 89 161',
  },
  {
    value: 'violet',
    labelKey: 'accentViolet',
    dark: '198 166 255',
    light: '104 58 164',
  },
  {
    value: 'pink',
    labelKey: 'accentPink',
    dark: '251 160 204',
    light: '155 44 101',
  },
  {
    value: 'amber',
    labelKey: 'accentAmber',
    dark: '252 196 106',
    light: '135 80 13',
  },
];

export function useAppAccent() {
  return useState('app-accent', () => 'theme');
}

export function useAppMark() {
  const accent = useAppAccent();
  const theme = useAppTheme();
  return computed(() => {
    const color =
      accentOptions.find((option) => option.value === accent.value)?.dark ??
      { ocean: '104 220 233', dusk: '247 173 146' }[
        theme.value as 'ocean' | 'dusk'
      ];

    return color
      ? `data:image/svg+xml,${encodeURIComponent(mark.replaceAll('#a7f3d0', `rgb(${color})`))}`
      : '/pinpilot.svg';
  });
}

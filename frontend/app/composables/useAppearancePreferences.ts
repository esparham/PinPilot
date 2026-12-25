import atkinsonSource from '~/assets/fonts/atkinson-hyperlegible-next.woff2?inline';
import plexSource from '~/assets/fonts/ibm-plex-sans.woff2?inline';

const systemFont = 'Inter, ui-sans-serif, system-ui, sans-serif';
const fontOptions = [
  { value: 'default', family: systemFont, face: null },
  {
    value: 'atkinson',
    family: `"Atkinson Hyperlegible Next", ${systemFont}`,
    face: {
      name: 'Atkinson Hyperlegible Next',
      source: atkinsonSource,
      weight: '200 800',
    },
  },
  {
    value: 'plex',
    family: `"IBM Plex Sans", ${systemFont}`,
    face: { name: 'IBM Plex Sans', source: plexSource, weight: '100 700' },
  },
];

export function getAppearanceFont(value?: string) {
  return (
    fontOptions.find((option) => option.value === value) ?? fontOptions[0]!
  );
}

export const appearanceOptions = {
  size: ['default', 'large', 'extra-large'],
  density: ['comfortable', 'compact'],
  motion: ['system', 'reduced'],
  contrast: ['lower', 'standard', 'higher'],
  font: fontOptions.map((option) => option.value),
};

type AppearancePreferences = {
  [Key in keyof typeof appearanceOptions]: string;
};

export function useAppearancePreferences() {
  return useState<AppearancePreferences>('appearance-preferences', () => ({
    size: 'default',
    density: 'comfortable',
    motion: 'system',
    contrast: 'standard',
    font: 'default',
  }));
}

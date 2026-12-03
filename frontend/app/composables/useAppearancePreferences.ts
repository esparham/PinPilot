export const appearanceOptions = {
  size: ['default', 'large', 'extra-large'],
  density: ['comfortable', 'compact'],
  motion: ['system', 'reduced'],
  contrast: ['lower', 'standard', 'higher'],
}

type AppearancePreferences = { [Key in keyof typeof appearanceOptions]: string }

export function useAppearancePreferences() {
  return useState<AppearancePreferences>('appearance-preferences', () => ({
    size: 'default',
    density: 'comfortable',
    motion: 'system',
    contrast: 'standard',
  }))
}

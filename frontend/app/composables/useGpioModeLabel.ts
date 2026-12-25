export function useGpioModeLabel() {
  const { t, te } = useI18n();

  function gpioModeLabel(mode: string) {
    const key = `gpioModes.${mode}`;
    return te(key) ? t(key) : mode;
  }

  return { gpioModeLabel };
}

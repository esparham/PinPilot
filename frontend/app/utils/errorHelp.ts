/** Keep server messages intact; guidance is a suggestion, not a diagnosis. */
export function errorHelpKind(message: string) {
  const text = message.toLowerCase();
  if (/gpiod/.test(text) && /not found|no module|install|missing/.test(text))
    return 'gpiod';
  if (/physical pull|pinfixedpull/.test(text)) return 'pull';
  if (
    /gpio busy|pin.*(?:in use|already|reserved)|resource busy|resource conflict/.test(
      text,
    )
  )
    return 'busy';
  if (/permission denied|operation not permitted/.test(text))
    return 'permissions';
  if (/remote i\/o|errno 121|errno 6/.test(text)) return 'wiring';
  if (
    /i2c|i²c/.test(text) &&
    /no such file|not found|not enabled|unavailable/.test(text)
  )
    return 'i2c';
  if (
    /spi|spidev/.test(text) &&
    /no such file|not found|not enabled|unavailable/.test(text)
  )
    return 'spi';
  if (/worker (?:stopped|interrupted)/.test(text)) return 'worker';
  return 'unknown';
}

export function apiErrorMessage(error: any, fallback: string): string {
  const detail = error?.data?.detail;
  if (typeof detail === 'string' && detail.trim()) return detail;
  if (Array.isArray(detail)) {
    const messages = detail
      .filter((item) => typeof item?.msg === 'string')
      .map(
        (item) =>
          `${Array.isArray(item.loc) ? item.loc.filter((part: unknown) => part !== 'body').join('.') + ': ' : ''}${item.msg}`,
      );
    if (messages.length) return messages.join('\n');
  }
  if (typeof detail?.message === 'string') return detail.message;
  return error?.message || fallback;
}

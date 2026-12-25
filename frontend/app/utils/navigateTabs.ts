export function navigateTabs(event: KeyboardEvent) {
  const keys = ['ArrowLeft', 'ArrowRight', 'Home', 'End'];
  if (!keys.includes(event.key)) return;

  const tablist = event.currentTarget as HTMLElement;
  const tabs = Array.from(
    tablist.querySelectorAll<HTMLButtonElement>('[role="tab"]'),
  );
  const current = tabs.findIndex((tab) => tab === event.target);
  if (current === -1) return;

  event.preventDefault();
  const target = {
    ArrowLeft: (current - 1 + tabs.length) % tabs.length,
    ArrowRight: (current + 1) % tabs.length,
    Home: 0,
    End: tabs.length - 1,
  }[event.key as 'ArrowLeft' | 'ArrowRight' | 'Home' | 'End'];
  tabs[target]?.focus();
  tabs[target]?.click();
}

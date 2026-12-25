import type { formatCode as format } from '../utils/formatCode';

type FormatterWindow = Window & {
  PinPilotFormatter?: { formatCode: typeof format };
};
let loading: Promise<void> | undefined;

// Classic scripts work in opaque-origin plugin frames without granting CORS or network access.
export async function formatCode(source: string, language: string) {
  const target = window as FormatterWindow;
  if (!target.PinPilotFormatter) {
    loading ??= new Promise<void>((resolve, reject) => {
      const script = document.createElement('script');
      script.src =
        document.querySelector<HTMLScriptElement>(
          'script[data-pinpilot-formatter]',
        )?.dataset.pinpilotFormatter ?? '/plugin-ui/v1/formatter.js';
      script.onload = () => resolve();
      script.onerror = () => {
        script.remove();
        loading = undefined;
        reject(new Error('Could not load code formatter'));
      };
      document.head.append(script);
    });
    await loading;
  }
  return target.PinPilotFormatter!.formatCode(source, language);
}

interface Confirmation {
  title: string;
  description?: string;
  action: string;
}

let resolveConfirmation: ((accepted: boolean) => void) | undefined;

export function useAppConfirm() {
  const confirmation = useState<Confirmation | null>(
    'app-confirmation',
    () => null,
  );

  function finish(accepted: boolean) {
    const resolve = resolveConfirmation;
    resolveConfirmation = undefined;
    confirmation.value = null;
    resolve?.(accepted);
  }

  function ask(request: Confirmation) {
    if (confirmation.value) return Promise.resolve(false);
    confirmation.value = request;
    return new Promise<boolean>((resolve) => {
      resolveConfirmation = resolve;
    });
  }

  return { confirmation, ask, finish };
}

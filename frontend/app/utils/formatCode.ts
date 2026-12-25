export async function formatCode(source: string, language: string) {
  if (language === 'json') return JSON.stringify(JSON.parse(source), null, 2);
  if (language === 'python') {
    const [
      { default: init, Workspace, PositionEncoding },
      { default: wasmUrl },
    ] = await Promise.all([
      import('@astral-sh/ruff-wasm-web'),
      import('@astral-sh/ruff-wasm-web/ruff_wasm_bg.wasm?url'),
    ]);
    const bytes = wasmUrl.startsWith('data:')
      ? Uint8Array.from(atob(wasmUrl.split(',')[1]!), (character) =>
          character.charCodeAt(0),
        )
      : await (await fetch(wasmUrl)).arrayBuffer();
    await init({ module_or_path: bytes });
    const workspace = new Workspace({}, PositionEncoding.UTF16);
    try {
      return workspace.format(source);
    } finally {
      workspace.free();
    }
  }
  const [{ parse }, { generate }] = await Promise.all([
    import('@babel/parser'),
    import('@babel/generator'),
  ]);
  return generate(
    parse(source, {
      sourceType: 'unambiguous',
      plugins: language === 'typescript' ? ['typescript'] : [],
    }),
  ).code;
}

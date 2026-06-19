import { evalScope } from '@strudel/core';

export async function loadModules() {
  console.log('📦 Loading Strudel modules...');

  // Use dynamic imports like the official Strudel site does
  const modules = await Promise.all([
    import('@strudel/core'),
    import('@strudel/draw'),
    import('@strudel/tonal'),
    import('@strudel/mini'),
    import('@strudel/webaudio'),
    import('@strudel/transpiler'),
  ]);

  // Merge all module exports into one object
  const allExports = modules.reduce((acc, mod) => ({ ...acc, ...mod }), {});

  evalScope(allExports);
  console.log('✅ Modules loaded:', Object.keys(allExports).length, 'exports');
  return allExports;
}

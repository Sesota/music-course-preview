#!/usr/bin/env node
/**
 * Headless Strudel audio exporter.
 *
 * Renders a Strudel pattern through the actual WebAudio engine (using
 * `web-audio-engine`'s StreamAudioContext) and writes the result to a WAV file.
 */

import { createWriteStream } from 'node:fs';
import { mkdir, readFile } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { finished } from 'node:stream/promises';

import yargs from 'yargs/yargs';
import { hideBin } from 'yargs/helpers';
import { StreamAudioContext } from 'web-audio-engine';
import { Writer as WavWriter } from 'wav';

import * as core from '@strudel/core';
import * as tonal from '@strudel/tonal';
import { mini } from '@strudel/mini';
import { webaudioOutput, registerSynthSounds } from '@strudel/webaudio';
import { samples } from 'superdough';

const __dirname = path.dirname(fileURLToPath(import.meta.url));

const { repl, s, setStringParser, stack } = core;
setStringParser(mini);

const argv = yargs(hideBin(process.argv))
  .scriptName('export_strudel_audio')
  .option('pattern', {
    type: 'string',
    demandOption: true,
    describe: 'Strudel mini-notation pattern (e.g. "bd*4, ~ sn ~ sn, hh*8")',
  })
  .option('cps', {
    type: 'number',
    default: 0.9,
    describe: 'Cycles per second (tempo)',
  })
  .option('cycles', {
    type: 'number',
    default: 8,
    describe: 'Number of cycles to render for the export',
  })
  .option('out', {
    type: 'string',
    demandOption: true,
    describe: 'Destination WAV file (e.g. public/anim/audio/lesson01_reference_pattern.wav)',
  })
  .option('samplePack', {
    type: 'string',
    default: 'auto',
    describe: 'Sample map identifier ("auto" prefers the local repo samples, falls back to Dirt on GitHub)',
  })
  .option('sampleRate', {
    type: 'number',
    default: 48000,
    describe: 'Sample rate for rendering',
  })
  .option('channels', {
    type: 'number',
    default: 2,
    describe: 'Number of audio channels',
  })
  .option('tail', {
    type: 'number',
    default: 0.5,
    describe: 'Extra seconds to capture after the last cycle for decay tails',
  })
  .option('warmup', {
    type: 'number',
    default: 0,
    describe: 'Seconds to spin the scheduler before recording (preloads samples to avoid first-hit dropouts). Default 0 — non-zero warmup introduces LFO phase drift across runs because the wall-clock duration of the warmup is not deterministic, and Strudel signal LFOs like sine.range() are keyed to context.currentTime. Pass --warmup 1 only if you actually need the dropout protection (sample-pack patterns).',
  })
  .option('mode', {
    type: 'string',
    choices: ['mini', 'js'],
    default: 'mini',
    describe: 'Interpret pattern as mini-notation or as a raw JS expression that returns a Strudel pattern',
  })
  .strict()
  .help().argv;

const {
  pattern,
  cps,
  cycles,
  out: outputPath,
  samplePack,
  sampleRate,
  channels,
  tail,
  warmup,
  mode,
} = argv;

const durationSeconds = cycles / cps + tail;
const LOCAL_SAMPLE_DIR = path.resolve(__dirname, '../media/strudel-samples/basic');

async function fileToDataUri(filePath) {
  const buffer = await readFile(filePath);
  const base64 = buffer.toString('base64');
  return `data:audio/wav;base64,${base64}`;
}

async function loadInlineSampleMap(manifestPath) {
  const json = JSON.parse(await readFile(manifestPath, 'utf8'));
  const baseDir = path.dirname(manifestPath);
  const hydrated = {};
  for (const [key, value] of Object.entries(json)) {
    if (key === '_base') {
      continue;
    }
    const entries = Array.isArray(value) ? value : [value];
    hydrated[key] = await Promise.all(
      entries.map((entry) => fileToDataUri(path.resolve(baseDir, entry)))
    );
  }
  return hydrated;
}

async function resolveSamplePack(specifier) {
  if (specifier === 'auto') {
    specifier = 'local';
  }
  if (specifier === 'local') {
    const manifest = path.join(LOCAL_SAMPLE_DIR, 'strudel.json');
    if (existsSync(manifest)) {
      const map = await loadInlineSampleMap(manifest);
      return { type: 'inline', map, baseUrl: '' };
    }
    console.warn('Local sample pack not found, falling back to Dirt samples.');
    return { type: 'remote', id: 'github:tidalcycles/dirt-samples' };
  }
  // Handle direct URLs (e.g., https://...)
  if (specifier.startsWith('http://') || specifier.startsWith('https://')) {
    return { type: 'remote', id: specifier };
  }
  return { type: 'remote', id: specifier };
}

// Provide a minimal window/navigator shim for libraries that expect a browser.
if (typeof globalThis.window === 'undefined') {
  globalThis.window = globalThis;
}
if (typeof globalThis.navigator === 'undefined') {
  globalThis.navigator = {};
}
const navigatorRef = globalThis.navigator;
navigatorRef.mediaDevices = navigatorRef.mediaDevices || {
  async getUserMedia() {
    return {};
  },
  async enumerateDevices() {
    return [];
  },
};

// Ensure Strudel and superdough see the same AudioContext instance.
class ExportAudioContext extends StreamAudioContext {
  constructor(options = {}) {
    if (ExportAudioContext.instance) {
      return ExportAudioContext.instance;
    }
    super({ sampleRate, numberOfChannels: channels, ...options });
    ExportAudioContext.instance = this;
  }
}

globalThis.AudioContext = ExportAudioContext;

// Polyfill Web Audio API classes for superdough's type checks
// Extract real classes from web-audio-engine's prototype chain
{
  const tempCtx = new StreamAudioContext();
  const classesToExtract = ['AudioNode', 'AudioScheduledSourceNode', 'OscillatorNode', 'GainNode', 'EventTarget'];
  const foundClasses = {};

  // Extract from oscillator and gain node prototypes
  for (const node of [tempCtx.createOscillator(), tempCtx.createGain()]) {
    let proto = node;
    while (proto && proto.constructor?.name !== 'Object') {
      const name = proto.constructor.name;
      if (classesToExtract.includes(name) && !foundClasses[name]) {
        foundClasses[name] = proto.constructor;
      }
      proto = Object.getPrototypeOf(proto);
    }
  }

  // Expose on globalThis
  for (const [name, cls] of Object.entries(foundClasses)) {
    if (typeof globalThis[name] === 'undefined') {
      globalThis[name] = cls;
    }
  }

  // AudioWorkletNode is not in web-audio-engine, provide a stub that never matches instanceof
  if (typeof globalThis.AudioWorkletNode === 'undefined') {
    globalThis.AudioWorkletNode = class AudioWorkletNode {};
  }
}

async function ensureDir(filePath) {
  await mkdir(path.dirname(filePath), { recursive: true });
}

async function wait(ms) {
  if (ms <= 0) return;
  await new Promise((resolve) => setTimeout(resolve, ms));
}

function polyfillNodes(context) {
  const ensure = (name, factory) => {
    if (typeof globalThis[name] !== 'undefined') {
      return;
    }
    globalThis[name] = class {
      constructor(ac = context, options = {}) {
        return factory(ac, options);
      }
    };
  };

  ensure('ChannelMergerNode', (ac, options = {}) => ac.createChannelMerger(options.numberOfInputs ?? 2));
  ensure('ChannelSplitterNode', (ac, options = {}) => ac.createChannelSplitter(options.numberOfOutputs ?? 2));
  ensure('StereoPannerNode', (ac) => ac.createStereoPanner());
  ensure('GainNode', (ac, options = {}) => ac.createGain(options));
}

async function render() {
  await ensureDir(outputPath);

  const context = new ExportAudioContext();
  polyfillNodes(context);
  const wavWriter = new WavWriter({ channels, sampleRate, bitDepth: 16 });
  const fileStream = createWriteStream(outputPath);

  const strudel = repl({
    defaultOutput: webaudioOutput,
    getTime: () => context.currentTime,
  });

  // Register built-in synthesizers (sine, sawtooth, square, triangle, etc.)
  await registerSynthSounds();

  const sampleConfig = await resolveSamplePack(samplePack);
  console.log(`[export] Loading samples: ${sampleConfig.type} - ${sampleConfig.id || 'inline'}`);
  if (sampleConfig.type === 'inline') {
    await samples(sampleConfig.map, sampleConfig.baseUrl);
  } else {
    await samples(sampleConfig.id);
  }
  console.log('[export] Samples loaded');

  // Give time for async sample loading to complete
  await wait(500);

  const buildPattern = () => {
    if (mode === 'js') {
      const context = { ...core, ...tonal, s, mini, stack };
      const factory = new Function(
        'context',
        `with (context) { return (${pattern}); }`
      );
      const result = factory(context);
      if (!result || typeof result.cps !== 'function') {
        throw new Error('JS expression must return a Strudel pattern');
      }
      return result.cps(cps);
    }
    return s(mini(pattern)).cps(cps);
  };

  await strudel.setPattern(buildPattern());

  await context.resume();

  if (warmup > 0) {
    await wait(warmup * 1000);
    strudel.stop();
    // small gap to ensure scheduler fully stops before restart
    await wait(100);
  }

  context.pipe(wavWriter);
  wavWriter.pipe(fileStream);

  await strudel.setPattern(buildPattern());

  await wait(durationSeconds * 1000);

  strudel.stop();
  await context.close();
  wavWriter.end();
  await finished(fileStream);
}

render()
  .then(() => {
    console.log(`✅ Exported ${cycles} cycles @ ${cps} CPS to ${outputPath}`);
  })
  .catch((error) => {
    console.error('Failed to export Strudel audio:', error);
    process.exitCode = 1;
  });

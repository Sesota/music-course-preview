# Audio Troubleshooting Guide

## WAV Header Corruption Issue (Feb 2026)

### Problem
The Node.js Strudel audio export script (`scripts/export_strudel_audio.mjs`) generates WAV files with **corrupt headers**. The `nframes` field in the WAV header reports incorrect values (e.g., 1 billion frames / 22,000+ seconds) when the actual audio is only a few seconds.

### Symptoms
- Pattern audio appears silent in rendered videos
- `_get_audio_duration()` returns absurdly large values (e.g., 22369 seconds)
- Temp clips are created when they shouldn't be
- Python's `wave` module reads wrong duration, but `ffprobe` reads correct duration

### Root Cause
The Web Audio API / wav-encoder in Node.js doesn't correctly finalize WAV headers for streaming/chunked audio data.

### Solution Applied
Updated `anim/manim_utils.py` `_get_audio_duration()` to:
1. Use **ffprobe first** (reads actual audio data, not just headers)
2. Fall back to Python's `wave` module only if ffprobe fails

### Verification
```bash
# Check WAV duration with ffprobe (correct)
ffprobe -v error -show_entries format=duration -of csv=p=0 file.wav

# Check WAV duration with Python wave module (may be wrong)
python3 -c "import wave; w=wave.open('file.wav'); print(w.getnframes()/w.getframerate())"
```

### Prevention
- Always verify audio duration with ffprobe after export
- Consider fixing the Node.js export script to write correct headers
- The current fix in `manim_utils.py` handles this automatically

## Web Audio API Polyfills (Feb 2026)

### Problem
The audio export script uses `web-audio-engine` to polyfill the Web Audio API in Node.js. When upgrading @strudel packages or superdough, the script may fail with errors like:
- `ReferenceError: AudioNode is not defined`
- `ReferenceError: AudioScheduledSourceNode is not defined`
- `ReferenceError: AudioWorkletNode is not defined`

### Root Cause
The `superdough` library uses `instanceof` checks against Web Audio API classes that don't exist in Node.js.

### Solution Applied
In `scripts/export_strudel_audio.mjs`, we extract the real class constructors from web-audio-engine's prototype chain:

```javascript
// Extract real classes from web-audio-engine's prototype chain
const tempCtx = new StreamAudioContext();
for (const node of [tempCtx.createOscillator(), tempCtx.createGain()]) {
  let proto = node;
  while (proto && proto.constructor?.name !== 'Object') {
    const name = proto.constructor.name;
    if (!globalThis[name]) {
      globalThis[name] = proto.constructor;
    }
    proto = Object.getPrototypeOf(proto);
  }
}

// AudioWorkletNode doesn't exist in web-audio-engine, provide a stub
if (!globalThis.AudioWorkletNode) {
  globalThis.AudioWorkletNode = class AudioWorkletNode {};
}
```

### Version Pinning
**CRITICAL**: @strudel packages must be pinned to exact versions in `package.json`:

```json
{
  "@strudel/codemirror": "1.2.5",
  "@strudel/core": "1.2.5",
  "@strudel/draw": "1.2.5",
  "@strudel/mini": "1.2.5",
  "@strudel/tonal": "1.2.5",
  "@strudel/transpiler": "1.2.5",
  "@strudel/webaudio": "1.2.5"
}
```

**Why?**
- Version 1.2.6 introduced `@kabelsalat/web` dependency that breaks Node.js
- Using `^1.2.5` allows npm to install 1.2.6+, breaking the audio export
- Multiple @strudel/core versions cause "loaded more than once" warnings (samples may not work)

## Available Audio Sources

### Built-in Synths (Work in Node.js)
```javascript
// Basic waveforms - always available
note("c4 e4 g4").s("triangle").attack(0.01).decay(0.3).sustain(0.3).release(0.5)
note("c4 e4 g4").s("sine")
note("c4 e4 g4").s("sawtooth")
note("c4 e4 g4").s("square")
```

### Dirt Samples (Work in Node.js)
One-shot percussion samples from tidalcycles/Dirt-Samples:
- `bd` (kick drums)
- `sn` (snares)
- `hh` (hi-hats)
- `casio` (3 variants: high, low, noise - NOT pitched)

### NOT Working in Node.js
- **GM Soundfonts**: Require browser-specific WebAudioFont APIs
- **Dough-Samples piano**: MP3 format, web-audio-engine only decodes WAV
- **Any MP3 samples**: web-audio-engine limitation

## Volume Mount for Videos

The Docker container bind-mounts `/path/to/music-course/public/anim/videos` to `/app/dist/client/anim/videos`. This means:
- **No rebuild needed** for video-only changes
- Rendered videos are immediately available to the frontend
- Only rebuild when code/config changes (not assets)

## Render Command Reminder

Always use the correct command with PYTHONPATH:
```bash
cd /path/to/music-course
PYTHONPATH=. python -m anim.video_dsl.cli anim/specs/lesson03_triad.py \
  --render --media-dir ./public/anim --use-wrapper -q l --disable-caching
```

Note: Use `--media-dir` (hyphen) with the CLI wrapper.

## Docker Build Performance

### Why Builds Are Slow
Docker builds can take 10-20+ minutes because:
1. `npm ci` downloads all dependencies (~500MB+)
2. `npm run build` compiles all Astro pages/components
3. Multi-stage Dockerfile runs `npm ci` twice (builder + production)
4. `--no-cache` flag forces full rebuild from scratch

### Faster Alternatives

**For content-only changes (MDX files, videos):**
```bash
# Run dev server directly on host - no Docker rebuild needed!
cd /path/to/music-course
npm run dev -- --host 0.0.0.0 --port 3333
```

**For testing with Docker (use cached build):**
```bash
# WITHOUT --no-cache (uses layer caching)
docker compose build web
docker compose up -d
```

**For video asset changes only:**
The `docker-compose.yml` bind-mounts `./public/anim/videos` directly. New rendered videos are immediately available without any rebuild.

### When Full Rebuild is Required
- `package.json` or `package-lock.json` changes
- `astro.config.mjs` changes
- Changes to components, layouts, or build configuration
- Changes to `Dockerfile` or Docker config

### Development Workflow Recommendation
1. Use `npm run dev` directly for rapid iteration (2 seconds to start)
2. Only use Docker for production testing or when sharing with team
3. After major changes, let Docker build run in background while you continue working

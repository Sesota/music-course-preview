# Pattern Audio Playback Plan

**Date:** 2025-11-25
**Owner:** GitHub Copilot (Idea Processing)
**Source Idea:** "Pattern audio playback in voiceover" (Music Course Backlog · Lesson 01 visual density initiative)

---

## Step 2 · Extract Core

- **Problem:** Learners watch the visualizations but never hear the actual Strudel pattern, so they cannot connect what they see to how it sounds.
- **Aha Moment:** Voiceover explains the groove *while* the real pattern plays underneath, letting viewers map beats, rests, and layers directly to sound.
- **Why This Beats Alternatives:** Keeps everything inside the Manim render pipeline (no video editor round-trips) and guarantees perfectly synced animation, narration, and music for review builds.

## Step 3 · Expand Options

| Type | Description | Pros | Cons |
| --- | --- | --- | --- |
| **Approach A** | Render voiceover with manim-voiceover, then auto-mix in a post step (ffmpeg) using a helper script | Reliable, deterministic, reusable for all scenes | Requires extra asset management and mixing step |
| **Approach B** | Use `self.add_sound()` to drop pattern audio as a separate track and keep voiceover untouched | No mixing needed, fast to prototype, leverages built-in Manim | Hard to duck voiceover, more manual timing, per-scene juggling |
| **Approach C** | Custom Manim voiceover service that emits multi-track audio (speech + pattern) in one pass | Cleanest long-term solution, minimal manual work once built | Higher upfront complexity, depends on deeper manim-voiceover changes |
| **Simpler #1** | Only add pattern audio during silent sections (no simultaneous mixing) | Zero mixing, immediate impact | Still misses “voiceover + music” overlap |
| **Simpler #2** | Publish audio files separately in repo and instruct editors to add them in post | No code changes | Not automated, diverges from goal of reviewable renders |
| **Dream Version** | Strudel headless renderer exports pattern stems per layer, custom service balances them live with parameterized ducking | Perfect sync, stems per sound, fully automated | Requires significant Strudel + audio pipeline engineering |

## Step 4 · Specify Feature

- **Concept:** Provide a lightweight pipeline so every VoiceoverScene can trigger real pattern audio underneath narration using shared helper utilities plus a reproducible audio asset workflow.
- **Educational Goal:** Learners immediately hear the groove that the animation discusses, reinforcing timing, layer density, and rests without waiting for a separate demo.
- **Proposed Visual/Audio Touchpoints:**
  1. Reference Timeline (linear) — pattern audio fades in as playhead starts sweeping.
  2. Reference Circular — pattern audio restarts when rotation begins for tempo comparisons.
  3. Stack Layers — each stacked layer pulses in sync with audible hits.
- **Integration Points:**
  - `anim/manim_utils.py` gains reusable helpers (`PatternAudioManager`).
  - Audio assets live under `public/anim/audio/` with naming convention `lessonXX_pattern_reference.mp3`.
  - `docs/STRUDEL_AUDIO_EXPORT.md` references concrete workflow + script for mixing voiceover with pattern audio.
  - `anim/lesson01_reference_linear.py` adopts the helper as first implementation.
- **Technical Requirements:**
  - Store normalized pattern audio (16-bit WAV or high-bitrate MP3, 48k). For now we can ship a temporary demo asset recorded from Strudel.
  - Provide CLI script (`scripts/mix_voiceover_with_pattern.py`) wrapping ffmpeg to merge gTTS voiceover clip + pattern audio with ducking (voiceover -1 dB, pattern -4 dB) and fade handles.
  - Extend VoiceoverHelpers with `play_pattern_audio()` to schedule audio cues with optional fade in/out and loop length.
  - Document how to rerun the mixing step whenever gTTS re-synthesizes a voiceover file (hash changes).
- **Complexity Estimate:** Medium (≈1 day). Requires new helper, asset plumbing, and one reference animation update.
- **Next Actions:**
  1. Add helper + CLI script to automate mixing (this PR).
  2. Commit initial pattern audio asset in `public/anim/audio/` (temporary reference export).
  3. Wire ReferenceLinear scene to call helper and verify synchronous playback.
  4. Update backlog + docs so the process is repeatable for future scenes.

## Step 5 · Open Questions

1. **Source Audio Authority:** Should the committed reference audio be treated as canonical, or will editors supply updated exports later?
2. **Multiple Pattern Variants:** Do we need per-layer stems (kick/snare/hihat) for future lessons, or is a single mixed render enough for Lesson 01?
3. **Licensing:** Are Strudel sample-based renders acceptable to check in, or should we recreate sounds with royalty-free instruments?

*(Pending responses, we’ll proceed with the single mixed reference render for Lesson 01 and keep the helper flexible for future stems.)*

---

## Status (Nov 25, 2025)

- ✅ VoiceoverScenes can schedule stems via `VoiceoverHelpers.play_pattern_audio()` (ReferenceLinear proves the plumbing)
- ✅ `scripts/mix_voiceover_with_pattern.py` covers ducking when we want a single mixed file
- ✅ **New:** `scripts/export_strudel_audio.mjs` spins up Strudel with `web-audio-engine` + Dirt samples to print real WAVs (see usage below)
- ✅ Built-in CLI warmup (`--warmup` seconds) preloads Dirt samples before we start recording, preventing first-hit dropouts
- ❌ (Deprecated) Python synthesizer removed — we no longer fake the groove inside Manim
- 🎯 **Next milestone:** Improve headless rendering fidelity (per-layer stems, local Dirt cache) and replace every placeholder asset with exports from the Node script

---

## Headless Strudel Export Plan (approved approach)

### Goal
Produce deterministic WAV stems directly from Strudel’s audio engine (same samples/effects) without screen-recording or DAW work. Assets must live under version control so VoiceoverScenes can rely on them.

### Architecture Overview
1. **Node script** (`scripts/export_strudel_audio.mjs`) uses `@strudel/core` + `@strudel/webaudio` to instantiate a scheduler.
2. **Offline audio context** provided by [`web-audio-engine`](https://www.npmjs.com/package/web-audio-engine) renders N cycles headlessly (no browser).
3. **Pattern configuration** (pattern string, CPS, cycle count, optional sample pack overrides) is passed via CLI flags or JSON file.
4. **PCM buffer → WAV** saved to `public/anim/audio/lessonXX_<name>.wav` (and optional MP3 via ffmpeg for smaller downloads).
5. Animations reference the exported WAV via `VoiceoverHelpers.play_pattern_audio()` or mix it with voiceover using the existing ffmpeg helper.

### Milestones & Tasks

| Step | Description | Owners/Notes |
| --- | --- | --- |
| 1 | **Prototype web-audio-engine render** ✅ | Implemented via `scripts/export_strudel_audio.mjs` + streaming polyfills |
| 2 | **CLI scaffolding** ✅ | `npm run export:audio -- --pattern "..." --out public/anim/audio/lesson01_reference_pattern.wav` |
| 3 | **Sample loading** ⏳ | Currently pulls Dirt samples from GitHub at runtime; follow-up to cache locally & document licensing |
| 4 | **Warmup & trimming** ✅ (warmup) / ⏳ (fades) | Added `--warmup` option; still need fades + auto-tail trimming |
| 5 | **Automation hooks** ✅ | Added `export:audio` npm script + documented usage |
| 6 | **Replace existing assets** ⏳ | Re-render Lesson 01 reference stem and remove placeholder WAV once fidelity validated |

### Open Considerations
- **Stems per layer**: we can extend the script later to solo specific sounds by muting layers when rendering.
- **Effects parity**: confirm that headless renders include the same effects chain as the browser (may require loading `samples/` and `effects` modules).
- **Licensing**: Strudel dough samples are CC0-friendly, but double-check before publishing audio in repo.

### Current Usage

```bash
# Example: render Lesson 01 reference groove for 8 cycles @ 0.9 CPS
npm run export:audio -- \
  --pattern "bd*4, ~ sn ~ sn, hh*8" \
  --cps 0.9 \
  --cycles 8 \
  --out public/anim/audio/lesson01_reference_pattern.wav \
  --warmup 1.5
```

- The script spins up Strudel via `@strudel/core` + `@strudel/webaudio`, feeds it into `web-audio-engine`’s `StreamAudioContext`, and captures raw PCM through a WAV writer.
- Options: `--samplePack` (defaults to `github:tidalcycles/dirt-samples`), `--sampleRate`, `--channels`, `--tail` (capture decay), `--warmup` (pre-roll before recording).
- Warmup now prevents first-hit dropouts; remaining limitation is Dirt download latency if the cache is cold (future local mirror task).

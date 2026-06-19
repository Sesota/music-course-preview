# Strudel Audio Export Workflow

**Status:** 📝 Research & Documentation
**Date:** November 23, 2025

---

## Goal

Export audio from Strudel patterns to integrate into Manim animations, syncing visual events with actual pattern playback.

---

## Challenge

Manim-voiceover is designed for speech, not music mixing. We need to:
1. Export pattern audio from Strudel
2. Mix it with voiceover narration
3. Sync visual events (dot pulses) with audio beats

---

## Baseline Implementation (Nov 25, 2025)

- ✅ **Pattern audio plan** documented in `docs/pattern-audio-playback-plan.md`
- ✅ **Scene helper** `VoiceoverHelpers.play_pattern_audio()` schedules stems directly inside VoiceoverScenes
- ✅ **Mixing utility** `scripts/mix_voiceover_with_pattern.py` wraps ffmpeg for ducking-ready mixes when needed
- ✅ **ReferenceLinear scene** now plays the stem while narration runs, proving the end-to-end flow
- ✅ **Headless export CLI** `scripts/export_strudel_audio.mjs` renders real Strudel audio (invoked via `npm run export:audio`)
- ✅ **Warmup option** (`--warmup`) spins the scheduler briefly before recording so Dirt samples finish downloading (no first-hit dropouts)

---

## Approach 1: Strudel REPL Recording (Built-in)

### Method

Strudel has built-in audio recording capabilities in the REPL.

### Steps to Test

1. **Open Strudel REPL**: https://strudel.cc
2. **Enter pattern**:
   ```javascript
   s("bd*4, ~ sn ~ sn, hh*8")
     .cps(0.9)  // Set tempo
   ```
3. **Look for record button** in the UI
4. **Record 2-3 cycles** worth of audio
5. **Export as MP3/WAV**

### Expected Output

- `pattern_reference.mp3` or `.wav`
- Clean, isolated pattern audio
- Exact timing for sync

### TODO

- [ ] Test if Strudel REPL has recording feature
- [ ] Document exact UI steps
- [ ] Determine best export format (MP3 vs WAV)
- [ ] Test audio quality and timing precision

---

## Approach 2: System Audio Capture

### Method

Use system audio recorder while Strudel plays the pattern.

### Tools

**macOS:**
```bash
# QuickTime Player → New Audio Recording → Select source
# OR use SoundFlower + Audacity
```

**Linux:**
```bash
# PulseAudio + Audacity
# OR ffmpeg screen capture with audio
ffmpeg -f pulse -i default -t 10 output.wav
```

**Windows:**
```bash
# Audacity with WASAPI loopback
```

### Steps

1. Set Strudel pattern to loop
2. Start system audio recording
3. Let it play for 5-10 seconds
4. Stop recording
5. Trim to exact cycle length in audio editor

### Pros/Cons

✅ Works immediately
✅ No Strudel modifications needed
❌ Manual trimming required
❌ May capture system sounds

---

## Approach 3: Strudel Headless Rendering

### Method

Run Strudel's audio engine headlessly (Node.js) to export audio files programmatically.

### Investigation Needed

```bash
# Check if Strudel has CLI tools
cd /path/to/strudel
ls packages/*/
grep -r "export" packages/*/README.md
```

### Possible Implementation

const pattern = 's("bd*4, ~ sn ~ sn, hh*8").cps(0.9)';

const audio = await renderAudio(pattern, duration);
await audio.export('pattern_reference.wav');
```
- [ ] Explore Strudel packages for audio export
- [ ] Check `/path/to/strudel/packages/` for relevant modules
- [ ] Test headless rendering capabilities
---

## Approach 4: Integration with Manim-Voiceover

### Current Limitation
2. Mix pattern audio manually
3. Replace voiceover file with mixed audio

### Workflow

```python
# In animation file
with self.voiceover(text="The pattern plays like this...") as tracker:
    # This generates: media/voiceovers/the-pattern-plays-[hash].mp3

    # Manual step (external script):
    # 1. Find generated voiceover file
    # 2. Mix with pattern audio using ffmpeg
    # 3. Replace file in place

#!/bin/bash
# mix_audio.sh
VOICEOVER=$1
  -filter_complex "[0:a]volume=1.0[v];[1:a]volume=0.7[p];[v][p]amix=inputs=2:duration=longest" \
  -y $OUTPUT
```

### Automation Idea

Create a custom Manim-voiceover service that:
- Accepts both speech and music tracks
- Returns mixed audio

**Progress:** `scripts/mix_voiceover_with_pattern.py` now automates the ffmpeg portion (gain staging, offsets, master trim). Future work: integrate this into a custom service so the replacement happens automatically.

---

## Approach 5: Headless Strudel Export Script (Implemented)

### Summary

- Script: `scripts/export_strudel_audio.mjs`
- Command: `npm run export:audio -- --pattern "bd*4, ~ sn ~ sn, hh*8" --cps 0.9 --cycles 8 --out public/anim/audio/lesson01_reference_pattern.wav --tail 0.5 --warmup 1.5`
- Engine: `@strudel/core` + `@strudel/webaudio` running inside `web-audio-engine`’s `StreamAudioContext`
- Output: 16-bit WAV in `public/anim/audio/`

### Key Features

1. **Real Strudel audio** – uses Dirt samples and the exact signal path from the REPL.
2. **Warmup preroll** – `--warmup` seconds to spin the scheduler before recording, ensuring samples are cached and beat 1 is intact.
3. **Tail capture** – `--tail` keeps decay after the final cycle so reverbs/delays aren’t clipped.
4. **Reusable CLI** – options for CPS, cycles, sample packs, sample rate, channels; easily scripted per lesson.

### Remaining Work

- Add automatic fade in/out + trimming.
- Cache Dirt samples locally (avoid repeated GitHub fetches in CI).
- Support per-layer stems (e.g., `--solo bd,sd,hh`).
- Provide npm shortcuts (e.g., `npm run export:lesson01-reference`).

---

## Approach 6: Placeholder + Post-Production

### Method (Current PoC Approach)

1. **Development**: Use voiceover-only animations
2. **Final production**: Add pattern audio in video editing software
3. **Tools**: DaVinci Resolve, Final Cut Pro, Premiere Pro

### Steps

1. Render animations with voiceover
2. Export pattern audio from Strudel (any method above)
3. In video editor:
   - Import rendered animation
   - Import pattern audio
   - Sync manually
   - Export final video

### Pros/Cons

✅ Flexible - can adjust timing easily
✅ Professional audio mixing tools
✅ No code changes needed
❌ Manual work for each animation
❌ Not integrated into development workflow

---

## Recommended Workflow (Iterative)

### Phase 1: PoC (Current) ✅
- Voiceover-only animations
- Fast iteration
- Get visual feedback

### Phase 2: Manual Export
- Use Approach 2 (System Audio Capture)
- Export reference pattern once
- Test mixing with one animation

### Phase 3: Semi-Automated
- Create mixing script (Approach 4)
- Document workflow
- Apply to all animations

### Phase 4: Fully Integrated (Future)
- Research Strudel headless (Approach 3)
- Custom Manim-voiceover service
- One-command render with music

---

## Next Actions

### Immediate (This Iteration)

1. [ ] Re-render `lesson01_reference_pattern.wav` via `npm run export:audio` (with `--warmup`) and drop into `public/anim/audio/`
2. [ ] Add short fade in/out + automatic trimming to the export script
3. [ ] Document gain staging & ducking expectations when layering stems with voiceover mixes

### Short-term (Next Iteration)

4. [ ] Cache Dirt samples locally or via `@strudel/sampler` to eliminate internet fetch latency
5. [ ] Add per-lesson npm aliases (e.g., `npm run export:lesson01-reference`)
6. [ ] Investigate per-layer stem rendering options (solo/mute arguments)

### Long-term (Future)

7. [ ] Build custom Manim-voiceover service for combined speech + pattern audio
8. [ ] Integrate Strudel audio engine deeper into Python tooling (direct CLI hooks)
9. [ ] Full automation: `astro build` generates videos with synced voiceover + pattern audio

---

## Resources

- Strudel REPL: https://strudel.cc
- Strudel Docs: https://strudel.cc/learn
- Strudel GitHub: `/path/to/strudel`
- Manim-voiceover: `/path/to/manim-voiceover`
- FFmpeg audio mixing: https://trac.ffmpeg.org/wiki/AudioChannelManipulation

---

## Status

**Current:** Phase 1 complete (voiceover-only)
**Next:** Test Approach 1 & 2 for manual export
**Blocker:** None - can proceed with manual workflow

---

**The animations work without music. Audio is enhancement, not blocker!** 🎵

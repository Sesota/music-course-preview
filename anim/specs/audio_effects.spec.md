# Animation Spec: Lesson 01 · Audio Effects Playground

**File**: `anim/lesson01_effects.py`
**Scene Class**: `AudioEffects`
**Duration**: 45–60 seconds
**Resolution**: 720p30 (final export 1080p60)
**Voiceover**: Yes (gTTS placeholder during dev)
**Audio**: Pattern stems per effect example (see below)

---

## Educational Goal

Help beginners *see* how Strudel's `.cutoff()`, `.shape()`, and `.room()` modifiers change the exact same drum loop. The animation should connect each effect knob to an intuitive visual metaphor (frequency spectrum, waveform squashing, room size) while real pattern audio plays so learners immediately hear the contrast.

---

## Scene Breakdown

### [0–5s] Title
- Fade in "Audio Effects Explained"
- Subtitle: `"bd*4, ~ sn ~ sn, hh*8"`
- Voiceover: "Audio effects transform your sound. Let's explore cutoff, distortion, and reverb."

### [5–20s] Low-Pass Filter (Cutoff)
- Show frequency axis, original vs filtered curve
- Highlight cutoff line sliding from 8 kHz → 4.2 kHz → 1.2 kHz
- Text callouts: "Bright", "Balanced", "Dark"
- Pattern audio swaps alongside each visual (see pattern examples)

### [20–35s] Distortion (Shape)
- Show sine wave morphing into clipped wave
- Display knob values 0.2, 0.5, 0.8
- Annotate with "Subtle warmth", "Noticeable grit", "Heavy fuzz"
- Sync each morph with the matching `.shape()` pattern playback

### [35–55s] Reverb (Room)
- Two rectangles (small room vs hall) with concentric waves
- Emphasize decay tails visually (fade-out opacity of rings)
- Voiceover: "room(0.1) is dry, room(0.9) is cavernous"

### [55–60s] Wrap-Up
- Split screen showing all three effects stacked on the same pattern
- Prompt: "Try chaining effects in the REPL"

---

## Visual Elements

- **Color scheme**: BLUE titles, ORANGE effect knobs, YELLOW highlights, GRAY explanatory text, BLACK background
- **Typography**: Title size 42, subtitles 30, code snippets monospace 26
- **Metaphors**:
  - Cutoff → frequency spectrum with sliding gate
  - Shape → waveform soft clipping
  - Room → expanding ripples inside rectangles

---

## Pattern Examples

All examples assume the shared groove + Dirt samples:

```javascript
samples('github:tidalcycles/dirt-samples')
setcps(0.9)
stack(
  s("bd*4").gain(1.0),
  s("~ sn ~ sn").gain(0.85),
  s("hh*8").gain(0.65)
)
```

### Cutoff Variations
| Setting | Strudel Code | Sonic Note |
| --- | --- | --- |
| Bright | `... .cutoff(8000)` | retains airy highs, minimal filtering |
| Balanced | `... .cutoff(4200)` | smooth hi-hats, matches lesson example |
| Dark | `... .cutoff(1200)` | muffled, focused mids |

### Distortion / Shape Variations
| Setting | Strudel Code | Sonic Note |
| --- | --- | --- |
| Warmth | `... .shape(0.2)` | gentle saturation |
| Crunch | `... .shape(0.5)` | obvious grit, still musical |
| Fuzz | `... .shape(0.8)` | aggressive clipping |

### Reverb / Room Variations
| Setting | Strudel Code | Sonic Note |
| --- | --- | --- |
| Tight | `... .room(0.1).size(0.2)` | small booth vibe |
| Studio | `... .room(0.4).size(0.5)` | natural room tail |
| Hall | `... .room(0.9).size(0.9)` | long, washy decay |

> **Playback plan**: capture 2–3 second audio stems for each row so the animation can swap stems in sync with the respective visuals.

---

## Audio Integration Strategy

1. Pre-render stems with `scripts/export_strudel_audio.mjs` using the shared base pattern + per-effect modifiers.
2. Label stems clearly (`cutoff_8000.wav`, `shape_05.wav`, etc.) for deterministic reuse.
3. Use `VoiceoverHelpers.pattern_audio_asset()` to trigger stems when text callouts enter.
4. Balance levels so effect transitions are obvious without clipping; duck voiceover by ~4 dB when audio plays.

---

## Technical Notes

- Reuse `VoiceoverHelpers.setup_voiceover_service()` for narration setup.
- Factor helper methods per effect (`show_cutoff_filter`, `show_distortion`, `show_reverb`) to keep scene readable.
- Consider promoting the frequency axes and waveform builders to `reference_scene_utils.py` if other specs need them later.

---

## Next Steps

- Implement declarative DSL version (`anim/specs/lesson01_audio_effects.py`) after confirming visuals.
- Record placeholder stems for each table row and verify they loop cleanly in Manim.
- Update Lesson 01 MDX once the new render is exported to `public/anim/videos/lesson01_effects/`.

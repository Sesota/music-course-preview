# Reference Pattern Implementation Guide

**Status**: ✅ Declarative specs + DSL runtime in production
**Date**: December 1, 2025

---

## Animation Production Flow (Always the Same)

Every video follows the same journey:

1. **Imperative Manim draft**
   - Build the scene Manim-style (fast iteration).
   - Render a first pass for visual feedback.

2. **Declarative DSL spec**
   - Convert the working Manim draft into `anim/specs/*.py`.
   - Render from the DSL to confirm parity.

3. **Audio pass**
   - Add voiceover text + pattern audio in the spec.
   - Render again with audio enabled.

Only after step 3 is the video considered complete. Keep this sequence consistent.

## What's Been Created

### 1. Declarative Animation Specs (`anim/specs/*.py`)
- ✅ `lesson01_reference_linear.py` – declarative linear timeline scene
- ✅ `lesson01_reference_circular.py` – declarative circular cycle scene
- ✅ `lesson01_reference_morph.py` – declarative morph + comparison scene
- ✅ `lesson01_cycle_clock.py` – declarative cycle clock + CPS walkthrough
- ✅ `lesson01_mini_notation.py` – declarative mini-notation building blocks
- ✅ `lesson01_swing_tempo.py` – declarative straight vs swing timing + tempo overview
- ✅ `lesson01_stack_layers.py` – declarative stack() layering walkthrough ending with the combined timeline
- Legacy `.spec.md` files remain for narrative context but runtime pulls from the Python specs above.

### 2. Core Utilities (`anim/pattern_utils.py`)
- ✅ `PatternParser` – parses mini-notation into event lists
- ✅ `ReferencePatternVisualizer` – creates reusable timelines, circular layouts, playheads
- Helper functions still power both the declarative DSL and any legacy hand-written scenes.

### 3. Video DSL Runtime (`anim/video_dsl/`)
- ✅ `video_dsl/cli.py` – renders specs directly (no manual Manim scripts needed)
- ✅ `video_dsl/components.py` – declarative building blocks (see cheat sheet below)
- ✅ `video_dsl/runtime.py` – executes specs via `DeclarativeScene`
- ✅ `video_dsl/audio_utils.py` – deterministic pattern stem hashing + caching helpers
- ✅ `video_dsl/README.md` – contributor onboarding for adding new components

### 4. Runtime Wrapper Scenes
- ✅ `Lesson01ReferenceLinearScene`, `Lesson01ReferenceCircularScene`, `Lesson01ReferenceMorphScene`
   - Each scene subclasses `DeclarativeScene` and simply points to the spec `video` object.

---

## Declarative DSL Cheat Sheet

All specs share the same structure:

```python
video = Video(...)
video.scenes = [Scene(..., visuals=[Write(...), FadeIn(...), Animate(...)])]

class LessonScene(DeclarativeScene):
      video = video
```

Key components currently available via `from video_dsl import ...`:

- `Title`, `Subtitle` – Typography helpers with consistent sizing
- `LinearTimeline` – DAW-style lanes + registered dots (`<ref>_dots`)
- `CircularReferenceView` – concentric rings + dots with stored radii metadata
- `LayerLabels` – left-aligned instrument labels synced to metadata
- `LayerDotReveal` – sequential timeline dot entrance
- `RadialDotReveal` – concentric reveal for circular dots
- `MorphTransition` – wraps `LinearTimeline` into a circle, preserving refs
- `PlayheadSweep` – create/sweep playheads (linear or circular) + auto dot highlights
- `SideBySideComparison` – swaps into the comparison layout used in the morph video
- `ScaleReference` – gentle punch-in/out for emphasis
- `CycleClockFace`, `ClockHand`, `ClockHandRotation`, `CycleCounter`, `CycleRotationLoop`, `CpsAnnotation` – building blocks for the cycle-clock style animations
- `PatternText`, `PatternBreakdown`, `MiniNotationComparison` – reusable overlays for explaining Strudel mini-notation syntax
- `BeatStrip`, `BeatSymbols`, `BeatPlayback`, `CycleDivisionBar` – visual primitives for rests, grouping, and per-beat highlighting
- `HitTimeline`, `HitPlayback`, `TimelineShiftArrows` – compare straight vs swing hits and animate custom playheads
- `Metronome`, `MetronomeSwing` – CPS to BPM explanation with a swinging metronome arm
- `LayerRow` – compact label + code + timeline rows for building up layers
- `HitTimeline` now supports `active_indices`/`inactive_opacity` so sparse patterns (like snares on beats 2 & 4) are readable

All components register metadata (events, layer counts, radii) on their mobjects so later scenes can reuse them without extra parsing.

---

## How to Render & Test

### Render via DSL CLI

All Lesson 01 reference videos render through the DSL wrapper (handles voiceover + audio automatically). SoX is installed on the render host, so `--use-wrapper` voiceover normalization works out of the box.

```bash
cd /path/to/music-course/anim

# Low quality (fast iteration)
python -m video_dsl.cli specs/lesson01_reference_linear.py \
   --render --media-dir ../public/anim --use-wrapper -q l --disable-caching --preload-audio auto

# Medium quality (content review)
python -m video_dsl.cli specs/lesson01_reference_circular.py \
   --render --media-dir ../public/anim --use-wrapper -q m --preload-audio auto

# High quality (final export)
python -m video_dsl.cli specs/lesson01_reference_morph.py \
   --render --media-dir ../public/anim --use-wrapper -q h --preload-audio force

# Batch all specs
../scripts/render_all_videos.sh -q m -- --preload-audio auto
```

- `--render` skips code generation and executes the scene immediately.
- `--media-dir` mirrors our repo structure (`public/anim/videos/<slug>` etc.).
- `--use-wrapper` runs the generated `DeclarativeScene` through Manim automatically.
- `--preload-audio auto` walks every scene, hashes each layer pattern, and ensures deterministic stems exist under `public/anim/audio/cache/`. Use `force` when stems must be regenerated (e.g., new parameters) and `skip` only when you are certain assets already exist.
- Drop `--disable-caching` once assets stabilize.

> 🌀 **Batch renders:** `scripts/render_all_videos.sh` iterates every matching spec (default `lesson*.py`) and forwards any extra CLI flags after `--`. Example: `scripts/render_all_videos.sh -q h -- --preload-audio force`.

> 💡 **Stem hashing**: filenames follow `pattern_<sha>.wav`, where the SHA is derived from pattern text + CPS + cycles + tail + sample pack. If multiple specs reuse the same configuration they automatically point to the same cache entry.

### Test Pattern Parser

```python
from pattern_utils import PatternParser

# Test parsing
events = PatternParser.parse_mini_notation("bd*4, ~ sn ~ sn, hh*8")
print(events)
# Expected:
# [('bd', 0.0, 0), ('bd', 0.25, 0), ('bd', 0.5, 0), ('bd', 0.75, 0),
#  ('sn', 0.25, 1), ('sn', 0.75, 1),
#  ('hh', 0.0, 2), ('hh', 0.125, 2), ...]
```

---

## Next Steps (Priority Order)

### Phase 1: Core Animations (✅ Done)

- Linear, circular, and morph specs all render through the DSL pipeline.
- Keep validating timing/voiceover pacing in `-q m` reviews before committing high-quality renders.
- Any visual tweaks now happen inside the spec components (no manual Manim rewrites).

### Phase 2: Audio Integration Refinement

4. **Capture Authentic Strudel Renders**
   - Compare REPL export vs synthetic stem
   - Decide whether to ship Strudel or synthesized audio in repo

5. **Leverage Mixing Script for Ducking**
   - Use `scripts/mix_voiceover_with_pattern.py` to replace cached voiceover
   - SoX is installed, so the script's conversion + fades now run without extra setup

### Phase 3: Refinement (After Coach Feedback)

6. **Adjust Timing & Pacing**
   - Based on review feedback
   - Slow down or speed up sections
   - Add pauses where needed

7. **Polish Visual Details**
   - Fine-tune colors
   - Adjust text sizes
   - Smooth animations
   - Add subtle effects

8. **Integrate into Lesson 01 MDX**
   - Handoff to @content-composer
   - Write transitional text
   - Place videos optimally

---

## Known Limitations (PoC)

- ⚠️ Playhead doesn't precisely highlight dots (simplified)
- ⚠️ Tempo changes are basic (scale transform)
- ⚠️ Audio ducking is manual (voiceover + stem currently layered separately)

These are intentional for rapid iteration. Will refine after feedback.

---

## Testing Checklist

### Linear Animation
- [ ] Renders without errors
- [ ] Timeline structure is clear
- [ ] Dots appear in correct positions
- [ ] Layer labels are readable
- [ ] Playhead sweep is smooth
- [ ] Duration is ~35-40s
- [ ] Voiceovers are audible

### Circular Animation (When Complete)
- [ ] Circles are concentric and clear
- [ ] Dots positioned correctly on circles
- [ ] Playhead rotates smoothly
- [ ] Multiple rotations look natural
- [ ] Duration is ~30-35s

### Morph Animation (When Complete)
- [ ] Transformation is smooth
- [ ] "Aha moment" is clear
- [ ] Connection point is visible
- [ ] Side-by-side sync works
- [ ] Duration is ~25-30s

---

## Troubleshooting

### Import Errors
```bash
# If pattern_utils can't be found:
export PYTHONPATH="${PYTHONPATH}:/path/to/music-course/anim"
```

### Voiceover Issues
```python
# If gTTS fails, check internet connection or use:
from manim_voiceover.services.recorder import RecorderService
self.set_speech_service(RecorderService())
```
- SoX is already installed; if you see conversion errors, confirm `/usr/bin/sox` is on `PATH` and rerun the DSL CLI.

### Slow Rendering
```bash
# Use lower quality for iteration:
manim -ql --format=mp4 lesson01_reference_linear.py ReferenceLinear
```

---

## File Locations

```
music-course/
├── anim/
│   ├── specs/
│   │   ├── lesson01_reference_linear.py      # declarative spec
│   │   ├── lesson01_reference_circular.py    # declarative spec
│   │   ├── lesson01_reference_morph.py       # declarative spec
│   │   └── reference-*.spec.md               # legacy prose references
│   ├── video_dsl/                            # runtime + components + CLI
│   ├── pattern_utils.py                      # shared parsing/visual helpers
│   ├── lesson01_reference_linear.py          # legacy direct Manim scene
│   ├── lesson01_reference_circular.py        # legacy direct Manim scene
│   └── lesson01_reference_morph.py           # legacy direct Manim scene
├── public/anim/audio/cache/                  # deterministic pattern stems (hashed filenames)
└── BACKLOG.md
```

---

## Collaboration Notes

**For AI Agents:**
- @visual-designer: Specs are ready for review/refinement
- @content-composer: Wait for all 3 animations before integration
- @backlog-manager: Track progress of circular and morph animations

**For You:**
1. Test render the linear animation
2. Provide feedback on visual style, pacing, clarity
3. I'll iterate based on your notes
4. Then we'll complete circular and morph animations
5. Finally integrate into lesson content

---

**Ready to render and review!** 🎬✨

# Video Rendering Instructions

**Last Updated**: December 28, 2025 09:35 UTC

---

## ⚠️ IMPORTANT: Virtual Environment

**ALWAYS activate the virtual environment before rendering:**

```bash
cd /path/to/music-course
source .venv/bin/activate
```

All dependencies (Manim, manim-voiceover, etc.) are already installed in `.venv/`. 
**Do NOT reinstall or create a new venv** - just activate the existing one.

---

## ✅ Current Status

### Lesson 01 Videos - COMPLETE ✅
All 8 Lesson 01 animations are rendered and ready:
- `lesson01_cycle_clock` ✅
- `lesson01_mini_notation` ✅
- `lesson01_stack_layers` ✅
- `lesson01_swing_tempo` ✅
- `lesson01_effects` ✅
- `lesson01_reference_linear` ✅
- `lesson01_reference_circular` ✅
- `lesson01_reference_morph` ✅

### Lesson 02 Videos - PARTIAL ⚠️
**3 out of 10 videos rendered successfully:**
- ✅ Step 1: Pitch Introduction (905 KB)
- ✅ Step 2: Scales (1.3 MB)
- ✅ Step 5: Automation (1.4 MB)

**7 videos need spec fixes** (use invalid actions like `Transform`, `Indicate`)

See `LESSON02_RENDERING_PROGRESS.md` for details.

---

## Quick Start: Rendering Videos

### 1. Activate Environment

```bash
cd /path/to/music-course
source .venv/bin/activate
```

### 2. Render a Single Video

```bash
python -m anim.video_dsl.cli anim/specs/SPEC_NAME.py \
  --render \
  --media-dir public/anim \
  -q l  # l=low, m=medium, h=high quality
```

### 3. Render All Lesson 01 Videos (Working Examples)

```bash
cd /path/to/music-course
source .venv/bin/activate

# These specs are tested and working:
python -m anim.video_dsl.cli anim/specs/lesson01_cycle_clock.py --render --media-dir public/anim -q m
python -m anim.video_dsl.cli anim/specs/lesson01_swing_tempo.py --render --media-dir public/anim -q m
python -m anim.video_dsl.cli anim/specs/lesson01_mini_notation.py --render --media-dir public/anim -q m
python -m anim.video_dsl.cli anim/specs/lesson01_stack_layers.py --render --media-dir public/anim -q m
python -m anim.video_dsl.cli anim/specs/lesson01_reference_linear.py --render --media-dir public/anim -q m
python -m anim.video_dsl.cli anim/specs/lesson01_reference_circular.py --render --media-dir public/anim -q m
python -m anim.video_dsl.cli anim/specs/lesson01_reference_morph.py --render --media-dir public/anim -q m
```

---

## Lesson 02 Specs Status

### ⚠️ Specs Need Correction

The Lesson 02 specs created (lesson02_*.py) are **specifications/blueprints** that describe WHAT should be animated, but they reference components and properties that don't exist in the actual `video_dsl` implementation.

**Current Issue**: The specs use:
- Custom component parameters that aren't implemented
- Components that may not exist (PianoRoll, ScaleGrid, etc.)
- Properties that don't match the actual component API

**To Fix**: Each spec needs to be rewritten to use only the components and properties that exist in:
- `anim/video_dsl/components.py` (actual implementations)
- Reference the working Lesson 01 specs for correct syntax

### ✅ What IS Ready

1. **Video embeds** - All 10 steps have video player embeds in the MDX file
2. **Paths configured** - Video paths point to correct locations
3. **Design documented** - Full visual design in `LESSON02_03_VISUAL_DESIGN.md`
4. **Frontend deployed** - Site is live and ready to show videos when they exist

---

## Quality Levels

- `-q l` = 480p15fps (Low - fast renders for testing, ~5 min/video)
- `-q m` = 720p30fps (Medium - good quality, ~10 min/video) **← Recommended**
- `-q h` = 1080p60fps (High - best quality, ~20 min/video)

---

## Output Locations

Videos render to:
```
/path/to/music-course/public/anim/videos/
├── lesson01_cycle_clock/
│   └── 720p30/Lesson01CycleClockScene.mp4
├── lesson02_pitch_intro/
│   └── 720p30/Lesson02PitchIntroScene.mp4
... etc
```

The Docker container volume-mounts `/path/to/music-course/public/` so rendered videos immediately appear on the live site.

---

## Troubleshooting

### "Module not found: anim"

Run from project root with proper module path:
```bash
cd /path/to/music-course
python -m anim.video_dsl.cli anim/specs/SPEC.py ...
```

### "Virtual environment not activated"

```bash
source .venv/bin/activate
```

### "Component not found" or "Property doesn't exist"

The spec file references components/properties that don't exist. Check `anim/video_dsl/components.py` for available components and their actual properties.

Reference working Lesson 01 specs for correct usage patterns.

---

## Next Steps for Lesson 02

1. **Option A: Use existing Lesson 01 animations** as placeholders while we build correct Lesson 02 specs

2. **Option B: Rewrite specs** one by one:
   - Start with simplest (lesson02_pitch_intro)
   - Use only existing components from `components.py`
   - Match parameter names to actual implementation
   - Test render each one
   - Fix issues incrementally

3. **Option C: Build new components** in `components.py` to match the design specs
   - Implement `PianoRoll` properly
   - Implement `ScaleGrid` properly
   - Implement other missing components
   - Then render with complete specs

---

## Summary

- ✅ **Environment ready**: `.venv` has all dependencies
- ✅ **Lesson 01 specs work**: 7 working examples to reference
- ⏳ **Lesson 02 specs need work**: Design docs exist but specs need implementation
- ✅ **Frontend ready**: Video embeds positioned, waiting for MP4 files

**To render working videos RIGHT NOW**: Use the Lesson 01 commands above.

## Voiceover SRT Regeneration

Every time you modify voiceover text, **re-render the video** to regenerate the `.srt` sidecar.
The subtitle files are generated during render; if the narration changes, the `.srt` must be updated too.

**To render Lesson 02 videos**: Specs need to be corrected to match actual component implementations.

---

**Pro tip**: Always run from project root, always activate `.venv` first, always check `components.py` for available components.

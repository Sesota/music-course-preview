# Declarative Video Content System

## Core Insight

The current Python code mixes three concerns:
1. **Content** (what to say, which pattern to show)
2. **Structure** (sequence of scenes, timing)
3. **Implementation** (low-level Manim details)

This makes videos:
- Hard to review without running code
- Difficult to maintain (content buried in code)
- Impossible to reuse patterns across videos
- Requires Python knowledge to edit transcriptions

## The "Aha Moment"

**"Video content should read like a script, not source code."**

Imagine opening a file and immediately seeing:
- What the narrator says
- Which patterns play
- What visual appears when
- How long each segment lasts

...without parsing Python classes and method calls.

---

## Variations & Approaches

### Approach 1: YAML-First (Full Declarative)

**Structure:**
```yaml
# lesson01_reference_linear.video.yaml
video:
  title: "Reference Pattern - Linear Timeline"
  duration: ~45s
  pattern: "bd*4, ~ sn ~ sn, hh*8"
  audio:
    pattern_file: "lesson01_reference_pattern.wav"
    voiceover_service: "gtts"

scenes:
  - name: intro
    duration: 6s
    voiceover: "Let's visualize our first complete drum pattern."
    visuals:
      - action: write
        element: title
        text: "The Reference Pattern"
        font_size: 48
      - action: write
        element: subtitle
        text: '"{pattern}"'
        font: monospace

  - name: build_timeline
    duration: 4s
    voiceover: "Here's a timeline divided into one cycle with three layers."
    visuals:
      - action: create
        component: LinearTimeline
        props:
          pattern: "{pattern}"
          width: 10
          height: 4

  - name: populate_events
    duration: 12s
    voiceover: |
      bd*4 creates four evenly-spaced kicks.
      Tildes are rests, so snare only plays twice.
      Hi-hats fire eight times per cycle.
    audio:
      pattern: play_after(0.5s)
    visuals:
      - action: fade_in
        element: layer_labels
      - action: animate_sequence
        component: LayerDots
        layers: [kick, snare, hihat]
        timing: staggered(0.5s)
```

**Generator:**
```bash
python scripts/generate_animation.py lesson01_reference_linear.video.yaml
# Output: anim/generated/lesson01_reference_linear.py
```

**Pros:**
- ✅ Completely declarative
- ✅ Non-programmers can edit content
- ✅ Easy to version control diffs
- ✅ Can generate multiple formats (Manim, ffmpeg, web)

**Cons:**
- ❌ Need to build entire DSL (lots of upfront work)
- ❌ Complex animations may need Python escape hatch anyway
- ❌ Debugging generated code is harder

---

### Approach 2: MDX-Style (Hybrid Content/Code)

**Structure:**
```mdx
---
title: Reference Pattern - Linear Timeline
pattern: "bd*4, ~ sn ~ sn, hh*8"
audio:
  pattern: lesson01_reference_pattern.wav
  voiceover: gtts
---

import { LinearTimeline, PlayheadSweep, LayerDots } from '@/components'

## Intro (6s)

> Let's visualize our first complete drum pattern.

<Title>The Reference Pattern</Title>
<Subtitle font="mono">"{pattern}"</Subtitle>

## Build Timeline (4s)

> Here's a timeline divided into one cycle with three layers.

<LinearTimeline
  pattern={pattern}
  width={10}
  height={4}
/>

## Populate Events (12s)

> bd*4 creates four evenly-spaced kicks.
> Tildes are rests, so snare only plays twice.
> Hi-hats fire eight times per cycle.

<PatternAudio start_after="0.5s" />

<LayerLabels />
<LayerDots
  layers={['kick', 'snare', 'hihat']}
  animate="staggered"
  lag={0.5}
/>

## Playhead Sweep (15s)

> Watch as all three layers complete in the same amount of time.

<PlayheadSweep
  timeline={timeline}
  events={events}
  sync_with="pattern_audio"
/>
```

**Transpiler:**
```bash
python scripts/transpile_video.py lesson01_reference_linear.mdx
# Output: anim/generated/lesson01_reference_linear.py
```

**Pros:**
- ✅ Familiar MDX-style syntax
- ✅ Content is readable without execution
- ✅ Can mix declarative + imperative (Python components)
- ✅ Transcription is literally markdown (easy to edit)
- ✅ JSX-like components map cleanly to Manim objects

**Cons:**
- ❌ Need to build MDX parser for Python
- ❌ Still learning a "framework" (but smaller than YAML DSL)

---

### Approach 3: Annotated Python (Lightweight)

Keep Python but add **structured comments** that tools can extract:

```python
"""
@video: Reference Pattern - Linear Timeline
@pattern: bd*4, ~ sn ~ sn, hh*8
@duration: ~45s
"""

class ReferenceLinear(VoiceoverScene):
    def construct(self):
        # @scene: intro
        # @duration: 6s
        # @voiceover: Let's visualize our first complete drum pattern.
        self._show_intro()

        # @scene: build_timeline
        # @duration: 4s
        # @voiceover: Here's a timeline divided into one cycle with three layers.
        timeline, dots = self._build_timeline()

        # @scene: populate_events
        # @duration: 12s
        # @voiceover: bd*4 creates four evenly-spaced kicks.
        # @audio: lesson01_reference_pattern.wav @ 0.5s
        self._populate_events(timeline, dots)
```

**Tools:**
```bash
# Extract video metadata for review
python scripts/extract_video_metadata.py lesson01_reference_linear.py
# Output: JSON with scenes, durations, transcriptions

# Generate video outline/script
python scripts/generate_script.py lesson01_reference_linear.py
# Output: Markdown file with full transcription + timings
```

**Pros:**
- ✅ Minimal disruption to current workflow
- ✅ No code generation needed
- ✅ Python is still "source of truth"
- ✅ Fast to implement (regex parsing)

**Cons:**
- ❌ Still mixing content with implementation
- ❌ Comments can get out of sync with code
- ❌ Less readable than pure declarative

---

### Approach 4: Pydantic-Based Runtime DSL (SELECTED ✅)

**Combines declarative structure with direct execution**

Use **Pydantic models** to create type-safe, declarative video specifications that execute directly inside a custom `DeclarativeScene`. Components render themselves at runtime—no intermediate `.py` files needed.

**Video spec file: `lesson01_reference_linear.py`**
```python
"""
Video specification for Reference Pattern - Linear Timeline
This declarative file generates the Manim animation code.
"""

from video_dsl import Video, Scene, Audio, DeclarativeScene
from video_dsl.actions import Write, Create, FadeIn, FadeOut, Animate
from video_dsl.components import (
    Title,
    Subtitle,
    LinearTimeline,
    LayerLabels,
    LayerDots,
    PlayheadSweep,
)


class ReferenceLinear(DeclarativeScene):
    """Scene runtime that knows how to execute Video specs."""
    video = video  # binds spec to runtime

# Video metadata and configuration
video = Video(
    title="Reference Pattern - Linear Timeline",
    duration=45,  # approximate seconds
    pattern="bd*4, ~ sn ~ sn, hh*8",
    audio=Audio(
        pattern_file="lesson01_reference_pattern.wav",
        voiceover_service="gtts",
        gain=-6.0
    )
)

# Declarative scene sequence
video.scenes = [
    Scene(
        name="intro",
        duration=6,
        voiceover="Let's visualize our first complete drum pattern.",
        visuals=[
            Write(Title("The Reference Pattern"), duration=1.0),
            Write(Subtitle(text=video.pattern, font="Monospace"), duration=1.0),
        ],
        transitions={"out": FadeOut()}
    ),

    Scene(
        name="build_timeline",
        duration=4,
        voiceover="Here's a timeline divided into one cycle with three layers.",
        visuals=[
            Create(
                LinearTimeline(
                    pattern=video.pattern,
                    width=10,
                    height=4,
                    ref_name="timeline"  # Reference for later scenes
                ),
                duration=2.0
            )
        ]
    ),

    Scene(
        name="populate_events",
        duration=12,
        voiceover="""bd*4 creates four evenly-spaced kicks.
                     Tildes are rests, so snare only plays twice.
                     Hi-hats fire eight times per cycle.""",
        audio=[
            video.audio.play(start_after=0.5)
        ],
        visuals=[
            FadeIn(LayerLabels(timeline="timeline"), duration=0.5),
            Animate(
                LayerDots(
                    timeline="timeline",
                    layers=["kick", "snare", "hihat"],
                    style="staggered",
                    lag=0.5
                )
            )
        ]
    ),

    Scene(
        name="playhead_sweep",
        duration=15,
        voiceover="Watch as all three layers complete in the same amount of time.",
        audio=[
            video.audio.play(sync_with="playhead", fade_out=0.3)
        ],
        visuals=[
            FadeIn(PlayheadSweep(timeline="timeline", ref_name="playhead"), duration=0.3),
            Animate(
                PlayheadSweep(
                    ref="playhead",
                    sync_with_audio=True,
                    pulse_dots=True
                )
            )
        ]
    )
]
```

**Execution & rendering:**
```bash
# Render directly from the spec (no intermediate code)
gen-vid specs/lesson01_reference_linear.py --render

# CLI loads the spec, validates the Pydantic `video`, instantiates
# the DeclarativeScene runtime, and calls `manim` under the hood.
```

**Why this is the winning approach:**

1. **✅ Declarative + Type Safe** - Pydantic validates structure at edit-time
2. **✅ Direct Execution** - Components run inside the DSL runtime (no scaffolding)
3. **✅ Self-Documenting** - Structure IS the documentation
4. **✅ Version Control Friendly** - Clear diffs, easy to review
5. **✅ Extensible** - Add new components without touching the runtime core
6. **✅ Gradual Migration** - Convert one video at a time
7. **✅ Escape Hatch** - Components can drop down to raw Manim when needed
8. **✅ Validation** - CLI verifies specs before rendering

**Package structure (runtime-focused):**
```
anim/
    video_dsl/
        __init__.py
        models.py          # Video, Scene, Visual, Audio (Pydantic models)
        runtime.py         # DeclarativeScene + execution helpers
        actions.py         # Write, Create, FadeIn, Animate, etc.
        components/
            __init__.py
            timelines.py     # LinearTimeline, CircularTimeline implementations
            playheads.py     # PlayheadSweep, PlayheadRotate
            text.py          # Title, Subtitle, CodeSnippet
            layers.py        # LayerDots, LayerLabels
            morph.py         # MorphTransition, side-by-side helpers
        cli.py             # gen-vid entry point (load + render)
        validators.py      # Spec validation helpers

    specs/
        lesson01_reference_linear.py
        lesson01_reference_circular.py
        lesson01_reference_morph.py
```
## Implementation Plan

### Phase 1: Core Runtime (Day 1-3)
- [ ] Create Pydantic models (`Video`, `Scene`, `Visual`, `Audio`)
- [ ] Implement `DeclarativeScene` runtime (executes scenes directly)
- [ ] Define base action classes (`Write`, `Create`, `FadeIn`, `Animate`)
- [ ] Build CLI (`gen-vid`) that loads spec + renders via Manim
- [ ] Create minimal example spec + render end-to-end

### Phase 2: Component Extraction (Day 4-6)
- [ ] Extract `LinearTimeline`, `LayerDots`, `LayerLabels` into runtime components
- [ ] Extract `PlayheadSweep`, `CircularTimeline`
- [ ] Extract morph helpers (`MorphTransition`, side-by-side)
- [ ] Create component registry / helper utilities

### Phase 3: First Migration (Day 7-8)
- [ ] Convert `lesson01_reference_linear.py` → runtime spec
- [ ] Render via `gen-vid --render`
- [ ] Compare with original (visual diff + QA)
- [ ] Document migration process + runtime patterns

### Phase 4: Validation & Tooling (Week 2)
- [ ] Add spec validation + lint command (`validate-vid`)
- [ ] Script: extract transcriptions → Markdown outlines
- [ ] Script: generate video catalog (durations, patterns, assets)
- [ ] Add type stubs for component APIs

### Phase 5: Batch Migration (Week 3)
- [ ] Migrate `lesson01_reference_circular.py`
- [ ] Migrate `lesson01_reference_morph.py`
- [ ] Migrate `lesson01_stack_layers.py`
- [ ] Update docs with real-world examples
- [ ] Publish migration guide for rest of course

### Phase 6: Advanced Features (Future)
- [ ] Visual editor (drag/drop timeline + scenes)
- [ ] YAML/MDX importers that hydrate Pydantic models
- [ ] Pattern audio auto-generation from Strudel snippets
- [ ] CI hook to render low-res previews per PR
## Design Decisions Made ✅
1. **Approach:** Pydantic-based runtime DSL (Approach 1 + 4 hybrid)
    - Type-safe Python with declarative structure
    - Standard `.py` specs exposing a `video` variable
    - Specs execute directly via `DeclarativeScene` (no file generation)
    - CLI loads, validates, and renders scenes in one step

2. **Type Safety:** Full Pydantic validation
   - Models: `Video`, `Scene`, `Visual`, `Audio`
   - Actions: `Write`, `Create`, `FadeIn`, `Animate`, etc.
   - Components: `Title`, `LinearTimeline`, `PlayheadSweep`, etc.

3. **Component Granularity:** Medium-level
   - High-level: `LinearTimeline` (encapsulates complexity)
   - Medium: `PlayheadSweep`, `LayerDots` (composable)
   - Low-level: Can access Manim primitives via custom components

4. **Migration Strategy:** Gradual
   - Keep existing `.py` files during transition
   - Convert one video at a time
   - Validate output matches original
5. **Invocation:** CLI command via pyproject.toml
    ```bash
    gen-vid specs/lesson01_reference_linear.py --render   # Render spec directly
    gen-vid specs/lesson01_reference_linear.py --preview  # Optional low-res preview
    ```

## Technical Architecture

### Pydantic Models (Core)

```python
# video_dsl/models.py
from pydantic import BaseModel, Field
from typing import List, Optional, Union

class Audio(BaseModel):
    pattern_file: str
    voiceover_service: str = "gtts"
    gain: float = -6.0

    def play(self, start_after: float = 0, sync_with: Optional[str] = None):
## Immediate Next Steps

### Step 1: Bootstrap the Runtime (Start Here)
```bash
cd /path/to/music-course/anim
mkdir -p video_dsl/components
touch video_dsl/{__init__.py,models.py,actions.py,runtime.py,cli.py}
```

### Step 2: Define Core Models
Create `video_dsl/models.py` with Pydantic models:
- `Video`, `Scene`, `Visual`, `Audio`, `AudioPlayback`
- Validation helpers (unique scene names, duration checks)

### Step 3: Implement Runtime
- `DeclarativeScene` subclass of `VoiceoverScene`
- Methods to iterate scenes, run voiceovers, dispatch actions
- Hook for components to access current scene context (e.g., `self.stage`)

### Step 4: Build CLI
Add to `pyproject.toml`:
```toml
[project.scripts]
gen-vid = "video_dsl.cli:main"
```

CLI responsibilities:
- Import spec module, extract `video` object (Pydantic)
- Instantiate runtime scene (e.g., `ReferenceLinearScene`)
- Shell out to `manim` with the runtime class name

### Step 5: Create Minimal Example
`specs/test_minimal.py` defines:
- `video = Video(...)`
- `class TestVideoScene(DeclarativeScene): video = video`
- Scenes include `Write(Title(...))`

### Step 6: Render End-to-End
```bash
cd anim
gen-vid specs/test_minimal.py --render -q l
```
- CLI validates spec, spins up runtime scene, and renders via Manim
- Confirm resulting video matches expectations

## Success Metrics

✅ **Phase 1 Complete When:**
- `gen-vid --render` runs end-to-end on minimal spec
- Runtime executes scenes (voiceover, visuals, audio) without manual glue
- Output video renders without errors

✅ **Phase 2 Complete When:**
- First real video converted
- Output matches original (visual diff)
- Components are reusable

✅ **Production Ready When:**
- 5+ videos rendered directly from specs
- Documentation + migration guides published
- CI validates specs + renders low-res previews
- Team prefers authoring specs over raw Python scenes

---

**This infrastructure will 10x productivity once it's in place!** 🚀

## Benefits Recap

1. **Readable** - Open a spec file, immediately understand content
2. **Maintainable** - Update transcription without touching Manim code
3. **Type-Safe** - Pydantic catches errors before rendering
4. **Reusable** - Components used across videos
5. **Versionable** - Clean git diffs of content changes
6. **Extensible** - Add new components without changing DSL
7. **Gradual** - Migrate one video at a time, no big bang
8. **Flexible** - Components can still drop to raw Manim when needed

```python
class Scene(BaseModel):
    name: str
    duration: float
    voiceover: str
    audio: List[AudioPlayback] = []
    visuals: List[Visual] = []
    transitions: dict = {}

class Video(BaseModel):
    title: str
    duration: int  # approximate total seconds
    pattern: str
    audio: Audio
    scenes: List[Scene] = []

    class Config:
        arbitrary_types_allowed = True
```

### Actions (Pydantic Models)

```python
# video_dsl/actions.py
from video_dsl.models import Visual

class Write(Visual):
    target: Union[str, 'Component']  # "Title(...)" or component instance
    duration: float = 1.0

class Create(Visual):
    target: 'Component'
    duration: float = 2.0

class FadeIn(Visual):
    target: Union[str, 'Component']
    duration: float = 0.5

class Animate(Visual):
    target: 'Component'
    # Animation parameters defined in component
```

### Components (Pydantic Models)

```python
# video_dsl/components.py
from pydantic import BaseModel

class Component(BaseModel):
    """Base class for all visual components"""
    ref_name: Optional[str] = None  # For referencing in later scenes

    def to_manim_code(self) -> str:
        """Generate Manim code for this component"""
        raise NotImplementedError

class Title(Component):
    text: str
    font_size: int = 48
    color: str = "WHITE"

class LinearTimeline(Component):
    pattern: str
    width: float = 10
    height: float = 4

    def to_manim_code(self) -> str:
        return f"""
        timeline, dots = ReferencePatternVisualizer.create_linear_timeline(
            pattern="{self.pattern}",
            width={self.width},
            height={self.height}
        )
        """
```

### Runtime Execution (No Code Generation)

```python
# video_dsl/runtime.py
from manim_voiceover import VoiceoverScene

class DeclarativeScene(VoiceoverScene):
    video: Video  # assigned by spec

    def construct(self):
        self._setup_voiceover()
        for scene in self.video.scenes:
            self._run_scene(scene)
        self.wait(0.5)

    def _run_scene(self, scene: Scene):
        with self.voiceover(text=scene.voiceover) as tracker:
            for visual in scene.visuals:
                self._dispatch_visual(visual)
            self._apply_padding(tracker.duration)

    def _dispatch_visual(self, visual: Visual):
        handler = self._handlers[type(visual)]
        handler(self, visual)
```
   - Fast implementation (Approach 3 wins)
   - Best maintainability (Approach 4 wins)
   - Non-programmer friendly (Approach 1 or 2 wins)

3. **How much Python do you want?**
    - None (pure YAML/MDX)
    - Some (template system)
    - Existing + metadata (annotated comments)

4. **Component granularity?**
    - High-level only (`<Timeline>` does everything)
    - Medium (`<Timeline>`, `<Playhead>`, `<Dots>` separate)
    - Low-level (expose all Manim primitives)

5. **Migration strategy?**
    - Gradual (keep existing .py files, migrate slowly)
    - Hard cut (convert everything at once)
    - Parallel (support both systems)

---

## Next Steps

Once decisions are made:

1. **Create the foundation** (`VideoTemplate`, core components)
2. **Migrate one scene** (probably `ReferenceLinear` since we understand it well)
3. **Document the pattern** (guide for converting others)
4. **Render & compare** (ensure quality matches)

**This infrastructure will 10x productivity once it's in place!** 🚀

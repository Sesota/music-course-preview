# Declarative Video Content System · Runtime Pivot

## Current Status (Prototype Complete)

- ✅ Built a **Pydantic-spec → Manim code generator** prototype (Phase 1 of the original plan)
- ✅ `gen-vid` CLI loads a spec and produces runnable Manim Python
- ✅ Minimal spec (`specs/test_minimal.py`) renders end-to-end
- ✅ Documentation + test coverage for the prototype

**Takeaway:** The prototype proved that declarative specs make lessons easier to read, validate, and review. Now we're pivoting to the **runtime DSL** so components render themselves without generating temporary Python files.

---

## Why Pivot to a Runtime DSL

| Code Generation (done) | Runtime DSL (goal) |
| --- | --- |
| Requires emitting intermediate `.py` files | Executes specs directly with `DeclarativeScene` |
| Custom behavior lives in generated code | Components encapsulate their own rendering logic |
| Harder to answer "how do I render this?" automatically | Runtime already knows how to render each component |
| Extra git noise (`generated/` directory) | No generated files, just the spec + runtime |

**Key objective:** *Specs should behave like scripts*. When you run them, the runtime orchestrates voiceovers, visuals, audio, and transitions automatically.

---

## Updated Architecture

```
anim/
  video_dsl/
    models.py        # Pydantic Video/Scene/Visual/Audio
    runtime.py       # DeclarativeScene + execution helpers
    actions.py       # Write/Create/FadeIn/etc
    components/
      timelines.py   # LinearTimeline, CircularTimeline
      playheads.py   # PlayheadSweep, PlayheadRotate
      morph.py       # MorphTransition, side-by-side helpers
      text.py        # Title, Subtitle, captions
      layers.py      # LayerDots, LayerLabels
    cli.py           # gen-vid (load spec + render)
    validators.py    # spec linting (future)
  specs/
    lesson01_reference_linear.py
    lesson01_reference_circular.py
    lesson01_reference_morph.py
```

**Spec pattern:**
```python
from video_dsl import Video, Scene, Audio, DeclarativeScene
from video_dsl.actions import Write
from video_dsl.components import Title

video = Video(...)

class Lesson01ReferenceLinear(DeclarativeScene):
    video = video
```

Running `gen-vid specs/lesson01_reference_linear.py --render -q l` loads the spec, instantiates the scene, and shells out to `manim` automatically—no generated files.

---

## Roadmap (Aligned with updated plan)

### Phase 1 · Core Runtime (in progress)
- [ ] Implement `DeclarativeScene` runtime (scene loop, voiceover context, action dispatch)
- [ ] Port CLI to "load spec + render" workflow
- [ ] Update minimal spec + tests to exercise runtime path

### Phase 2 · Component Extraction
- [ ] Extract `LinearTimeline`, `LayerDots`, `LayerLabels`
- [ ] Extract `PlayheadSweep`, `CircularTimeline`
- [ ] Extract morph helpers (wrap guides, side-by-side comparison)

### Phase 3 · First Real Migration
- [ ] Convert `lesson01_reference_linear.py` to spec + runtime scene
- [ ] Render via CLI and compare with original output
- [ ] Document migration steps + gotchas

### Phase 4 · Validation + Tooling
- [ ] Spec lint command (`validate-vid`)
- [ ] Script to export transcripts + asset manifests
- [ ] IDE type stubs / helper docs

### Phase 5 · Batch Migration
- [ ] `lesson01_reference_circular.py`
- [ ] `lesson01_reference_morph.py`
- [ ] `lesson01_stack_layers.py`
- [ ] Publish migration playbook

### Phase 6 · Future Enhancements
- Visual editor / web timeline builder
- YAML/MDX importers that hydrate the Pydantic models
- Automatic Strudel audio rendering hooks
- CI job to render low-res previews per PR

---

## Immediate TODOs

1. **Replace code-generation CLI** with runtime execution
2. **Move morph helpers** (wrap guides, playhead rotations, dot highlights) into reusable component modules
3. **Implement runtime component adapters**
   - `LinearTimelineComponent.render(scene)`
   - `MorphTransitionComponent.animate(scene)`
4. **Update specs** (starting with `lesson01_reference_morph`) to rely on runtime components
5. **Render via new pipeline** and embed output on lesson pages

---

## Success Criteria

| Milestone | Evidence |
| --- | --- |
| Phase 1 | `gen-vid --render specs/test_minimal.py` produces video with no intermediary files |
| First migration | `lesson01_reference_linear.py` spec renders identically to legacy version |
| Production ready | 5+ lessons rendered via runtime, docs + CI updated, team adopting specs |

---

## TL;DR

- We proved the declarative spec idea with a codegen prototype
- We're now pivoting to a **runtime DSL** so components know how to render themselves
- Plan + summary updated; implementation work now focuses on the runtime path and migrating real lessons

Let's build it. 🚀

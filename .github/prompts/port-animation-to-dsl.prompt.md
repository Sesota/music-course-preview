---
description: Port legacy animations into the declarative video DSL
argument-hint: Specify animation filename(s) or lesson number
tools: ['read', 'search', 'todos', 'problems']
---

Convert an existing Manim animation into the shared declarative pipeline by following these steps:

## 1. Prep & Context

1. **Collect requirements**
   - Review the animation creation + specs instructions in `.github/instructions/`
   - Skim `anim/IMPLEMENTATION_GUIDE.md` for the latest DSL expectations
   - Confirm the legacy animation's goal, audio needs, and runtime in `anim/lessonXX_*.py`
2. **Plan the port**
   - Decide on the new spec filename `anim/specs/lessonXX_concept.py`
   - List any visuals that require new DSL components
   - Note voiceover lines + audio assets you need to reuse

## 2. Build / Extend Components

3. **Reuse existing components first**
   - `LinearTimeline`, `CircularReferenceView`, `PlayheadSweep`, etc. already register metadata refs automatically
4. **Add new components only when necessary**
   - Implement in `video_dsl/components.py` with docstrings, metadata storage, and ref registration
   - Export via `video_dsl/__init__.py`
   - Keep components declarative (state in `build`, animation logic in `animate`)
5. **Document additions**
   - Update `anim/IMPLEMENTATION_GUIDE.md` (or relevant docs) whenever new components or workflows appear

## 3. Author the Spec

6. **Create the spec file**
   - Import `Video`, `Scene`, `Audio`, `Write`, `FadeIn`, `Animate`, etc.
   - Define a `video = Video(...)` with accurate duration, audio, and metadata
   - Fill `video.scenes` with ordered `Scene` objects, each describing voiceover + visuals
   - Use descriptive `ref_name`s so later scenes can reuse mobjects without re-building
7. **Runtime wrapper**
   - Define `class LessonXXConceptScene(DeclarativeScene)` and assign `video = video`
   - No additional logic should live here

## 4. Validate

8. **Render through the CLI**
   ```bash
   cd anim
   python -m video_dsl.cli specs/lessonXX_concept.py \
     --render --media-dir ../public/anim --use-wrapper -q l --disable-caching
   ```
   - Fix any runtime errors, missing refs, or audio paths
   - Re-run at `-q m`/`-q h` once visuals are locked
9. **Check outputs**
   - Confirm video + audio land under `public/anim/videos/lessonXX_concept/`
   - Review timing, text legibility, and audio balance

## 5. Wrap Up

10. **Documentation & status**
    - Update relevant checklists/backlog items
    - Note new capabilities or gotchas in `IMPLEMENTATION_GUIDE.md`
11. **Provide summary**
    - Files touched + why
    - Command(s) run for rendering/validation
    - Follow-up work (e.g., rerender at higher quality, integrate into MDX)

Use this process every time you migrate another animation so the pipeline stays consistent and maintainable.

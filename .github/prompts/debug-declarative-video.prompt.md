---
description: Debug declarative video specs and align them with legacy renders
argument-hint: Provide spec path(s) or scene names you need to debug
tools: ['read', 'search', 'todos', 'problems']
---

Use this runbook whenever a declarative video spec diverges from its legacy reference.

## 1. Capture the Divergence
1. Identify the spec file, scene, and media output that regressed (timing, layout, audio, colors, pacing).
2. Collect the last known-good render (legacy Manim scene or previous declarative output) for reference.
3. Write down the exact CLI command—including `--preload-audio auto`, quality, and media dir—that reproduces the problem.

## 2. Reproduce Locally
1. From `anim/`, run:
   ```bash
   python -m video_dsl.cli specs/<file>.py \
     --render --media-dir ../public/anim \
     --use-wrapper --preload-audio auto -q l
   ```
2. If stems changed (pattern, CPS, pack, tail), rerun with `--preload-audio force` to rebuild audio caches.
3. Capture console warnings, stack traces, or component diagnostics for later notes.

## 3. Inspect the Spec & Components
1. Review the spec’s `Video`/`Scene` definitions for durations, easing, positions, and `ref_name` reuse.
2. Check component metadata (`LayerDotReveal`, playheads, overlays, captions) plus helper utilities for drift.
3. Verify audio metadata (pattern hash, cycles, CPS) and rebuild stems when hashes differ from expectations.

## 4. Tune & Fix
1. Prefer editing the spec (timings, colors, transforms) to restore the intended look/feel.
2. When multiple specs share the bug, patch `video_dsl/components.py`, `reference_scene_utils.py`, or helper modules.
3. Update documentation or prompts if component behavior or debugging techniques change.

## 5. Validate & Compare
1. Re-render the declarative spec at the same quality and compare against the legacy/previous output frame-by-frame.
2. Capture before/after screenshots, timestamps, or duration deltas; note audio sync improvements.
3. Optionally render the legacy scene again for side-by-side playback.

## 6. Wrap Up
1. Document commands run, files changed, and unresolved items in your summary or backlog notes.
2. Ensure corrected media lands in `public/anim/videos/...` and flag any MDX/lesson references that need updates.
3. Log follow-up tasks (e.g., higher-quality renders, systemic fixes) so future agents can continue the workflow.

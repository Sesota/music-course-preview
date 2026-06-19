````prompt
---
description: Review whether documentation, instrumentation, prompts, or custom agents need updates after code changes
tools: ['read', 'search', 'todos', 'problems']
---

Use this prompt whenever a feature lands and you need to ensure the knowledge surface stays accurate.

## 1. Collect Signals
1. Check `git status` (or recent summaries) to understand which files changed.
2. Skim relevant instruction files in `.github/instructions/`, agent briefs under `.github/agents/`, and existing prompts under `.github/prompts/`.
3. Note any new components, scripts, or workflows that contributors must learn about (e.g., CLI flags, helper modules, rendering steps).

## 2. Decide What to Update
4. Documentation: `anim/IMPLEMENTATION_GUIDE.md`, `ARCHITECTURE.md`, quick references, or README sections that describe the affected workflow.
5. Instrumentation: scripts, logging notes, or operational runbooks that must mention new flags or verifies.
6. Prompts & agents: ensure any assistant instructions point to the latest process so future automation stays aligned.

## 3. Apply Changes
7. Edit the chosen doc(s) with concise explanations of the new behavior, including commands/examples.
8. If you touched prompts or agent briefs, explicitly mention the new expectations (e.g., "always run `--preload-audio auto` before rendering").
9. Cross-link resources where helpful (implementation guide, scripts, audio cache paths, etc.).

## 4. Verify & Summarize
10. Re-run quick renders or tooling commands if documentation references them.
11. Provide a summary of:
    - Which docs/prompts/agents were updated and why
    - Any open follow-ups (e.g., additional playbook work)

Following these steps keeps the documentation and automation surface in lockstep with the code base.
````

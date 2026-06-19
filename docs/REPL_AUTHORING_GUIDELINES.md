REPL Authoring Guidelines

Purpose

This short guide collects practical rules and checks to follow when authoring Strudel MiniRepl examples for this site. Follow these to avoid playback errors and ensure examples work reliably in our (sometimes network-restricted) deployment.

Checklist

- Use numeric mini-notation with `n("...")` for degree-based patterns
  - When you want to write patterns using scale degrees (0, 1, 2, ...), always use `n("...")` rather than `note("...")`.
  - Example: `n("0 2 4 7").scale("C:major")` maps degrees cleanly to pitches.
  - Why: `n(...)` is the proper mini-notation wrapper for numeric degree lists; using `note("...")` with numbers can produce ambiguous/incorrect mappings and may generate out-of-range notes (e.g., octave -1).

- Prefer `numbers + .scale(...)` for compact, transposable patterns
  - Writing `n("0 2 4 7").scale("Eb:major")` is portable and easy to transpose.
  - This keeps examples short and makes it easy to change keys without editing every pitch.

- If you use `note("...")`, use explicit pitch names for safety
  - Use explicit pitches (`g4`, `eb5`, etc.) when you need exact notes and want to avoid scale mapping.
  - Example: `note("g4 eb5 d5")`

- Check for out-of-range notes when using degrees
  - If you see console warnings like `[getTrigger] error: not a note: "C-1"`, the pattern mapped to a pitch below the playable range.
  - To fix: either use `n("...")` with an appropriate octave offset (e.g., `n("-1 0 1").scale("Eb:major")`) or switch to explicit pitch names.

- Sine-wave synths often need higher gain
  - Sine wave outputs are quieter than other waveforms in the Strudel synth set. When using `s("sine")`, set `.gain(5)` (or similar higher value) to make the sound audible.
  - Example: `p.s("sine").gain(5)`
  - Why: This project uses a set of synths where default gain for sine may be too low for clear perception, especially for low-frequency kicks.

- Avoid remote sample manifests in prebake when running offline
  - The site runs in network-restricted environments. Do not rely on `samples('github:...')` in `prebake.js` unless you vendor the samples locally.
  - Use synth-only patterns (sine, triangle, sawtooth, square) when you want examples to work offline.

- When adding new MiniRepl patterns, run a quick local test
  - Build and start the site locally (or run the container) and open the page.
  - Watch the browser console for:
    - `Failed to fetch` (indicates remote requests blocked)
    - `[getTrigger] error: not a note:` (out-of-range degree mapping)
    - Warnings about multiple `@strudel/core` loads (harmless but worth checking if you change packages)

Where to update

- `src/components/prebake.js` — controls what synths/samples are prebaked on startup. Keep it focused on `registerSynthSounds()` for offline reliability.
- `docs/REPL_AUTHORING_GUIDELINES.md` — this file. Update it if you discover new gotchas.

If you prefer, I can add a small automated lint check that scans `src/pages/**/*.mdx` for `samples('github:` usages and warns, or for `note("` with numeric tokens and suggest `n("` instead. Let me know if you want that.
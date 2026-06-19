Title: Offline REPL fixes and notes

Overview

This document explains the recent changes made to ensure Strudel MiniRepl examples play correctly when the site is running in a network-restricted environment (no outbound access to GitHub/raw content). The goal was to keep interactive examples working without requiring remote assets or extra user steps.

What was breaking

- On load the client tried to "prebake" Dirt-Samples by resolving a remote manifest on GitHub (`tidalcycles/Dirt-Samples`). In network-restricted environments this remote fetch fails and caused an unhandled fetch error that blocked part of the REPL initialization.
- Some lesson examples (and the remix sketch on `/songs`) referenced Dirt-Samples sample banks; these caused the client to attempt additional remote requests when played.
- Browsers also require a user gesture to resume/create an AudioContext in some cases; that can prevent sound if AudioContext wasn't created from a user action.

What I changed

1. Remove remote Dirt-Samples prefetch from prebake

- File: `src/components/prebake.js`
- Change: stopped calling `samples('github:tidalcycles/Dirt-Samples', ...)` during startup. Instead we only call `registerSynthSounds()` and do not attempt to fetch external manifests.
- Why: avoiding the remote fetch prevents the "Failed to fetch" error when GitHub is blocked.

2. Replace sample-driven beat with synth-only percussion

- File: `src/pages/songs.mdx`
- Change: The remix example originally used `s('bd sd ...').bank('RolandTR808')` (Dirt-Samples). I replaced that with a small synth-based kick/hat implementation built from basic waveforms (`sine`, `triangle`). This ensures the example plays without remote assets.
- Why: You said you only need basic waves — these are provided by the bundled Strudel synths and require no sample downloads.

3. (Transient) added an "Enable Audio" helper while debugging

- File: `src/components/EnableAudio.astro` and included it in `src/pages/songs.mdx` briefly while testing audio-initialization issues.
- Status: The helper has been removed from the page because the site now initializes and plays offline without it.

Notes about the MiniRepl and synths

- The MiniRepl relies on `@strudel/webaudio` which provides built-in synths capable of `s('sine')`, `s('triangle')`, `s('sawtooth')`, and `s('square')` waveforms. Those are registered via `registerSynthSounds()` during prebake.
- The `prebake.js` file was simplified to only register the synth sounds so the editor initializes quickly and reliably offline.

Files changed (high level)

- Modified: `src/components/prebake.js` — removed remote Dirt-Samples fetch; register synths only
- Modified: `src/pages/songs.mdx` — removed sample-driven beat, replaced with synth-only kick/hat; removed the temporary EnableAudio import
- Modified: `src/components/UnifiedSidebar.astro` — added link to `/songs` (navigation)

How to revert to sample-driven examples later (optional)

If you later want Dirt-Samples examples to work in this deployment you have two main options:

A) Vendor the samples locally
- Copy the required subset of Dirt-Samples into the repo (e.g., `public/strudel-samples/`) and update the examples and `prebake.js` to use the local manifest path (e.g. `samples('/strudel-samples/strudel.json', ...)`). This requires adding sample WAV files to the repo or to the container image.

B) Allow outbound fetches to GitHub
- If the runtime environment permits outbound HTTPS to raw GitHub, the original `samples('github:tidalcycles/Dirt-Samples')` pattern will work again.

Testing instructions

1. Build and run the frontend as usual (see README/Deployment docs):
   - `docker compose build web`
   - `docker compose up -d web`
2. Open `http://localhost:9006/songs` and press the REPL "Play" button; examples that use synth waveforms should produce audio without requiring any additional clicks or remote fetches.
3. If you plan to restore sample-driven patterns, either vendor the samples or enable outbound fetches as noted above.

Contact / next steps

- If you'd like me to vendor a small set of Dirt-Samples (kick/snare/hat) into `public/strudel-samples/` and wire `prebake.js` to use that local manifest, I can add them and update the examples to use those local samples.
- If you prefer synth-only examples permanently, I can scan the repo for other `samples('github:` usages and replace or guard them similarly.


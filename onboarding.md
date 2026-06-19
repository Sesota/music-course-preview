# Onboarding Guide

This repository is an **interactive music education platform** built around **Strudel live coding**, **Astro/React lesson pages**, and a **Python/Manim animation pipeline**. It is both a learner-facing website and an internal content-production workspace for lessons, videos, and audio-analysis experiments.

This guide summarizes the project architecture, setup, key files, and the most important context for a new developer, especially someone working on the **appendix sound / violin-cello synthesis** area.

## What this project is

The repo has three big responsibilities:

1. **Serve the course website**
   - Astro pages and MDX lessons
   - React/Astro interactive components
   - Strudel-powered in-browser examples
2. **Produce visual teaching assets**
   - Python/Manim scenes
   - Declarative video DSL specs
   - Rendered MP4/SRT/audio assets under `public/anim/`
3. **Support content-production workflows**
   - Video chat agent for per-video editing help
   - Audio export scripts
   - Analysis artifacts used to improve appendix sound content

## Main tech stack

| Area | Stack |
| --- | --- |
| Frontend | Astro 5, React 19, MDX, Tailwind CSS |
| Live coding / audio | Strudel packages (`@strudel/core`, `@strudel/mini`, `@strudel/webaudio`, etc.) |
| Backend service | Python 3.12, FastAPI, Uvicorn, python-dotenv |
| Animation system | Manim 0.19, custom declarative `video_dsl` |
| Testing | Playwright |
| Tooling | Node.js, npm, Poetry, Docker, ffmpeg, ffprobe |
| Analysis tooling | Python, NumPy, SciPy, ffmpeg, ffprobe |

## High-level architecture

### 1. Web app layer

The website is an **Astro route-based app**:

- `src/pages/` contains routes
- `src/layouts/` provides shared page shells
- `src/components/` contains reusable UI and interactive widgets
- `public/` contains static assets served directly by Astro

Typical page flow:

1. A route in `src/pages/` is loaded
2. It renders through `MainLayout.astro` or `LessonLayout.astro`
3. The page embeds components such as `MiniRepl` or `VideoPlayer`
4. Static media is served from `public/anim/**`

### 2. Video/animation layer

The animation system lives under `anim/`:

- `anim/specs/` holds declarative video spec files
- `anim/video_dsl/` contains the DSL models, components, runtime, and CLI
- `anim/*.py` also contains legacy Manim scenes and helpers

Pipeline:

1. A spec defines a `Video` with scenes, visuals, audio, and voiceover
2. `anim/video_dsl/cli.py` validates and optionally renders it
3. `anim/video_dsl/runtime.py` executes the spec using Manim
4. Rendered output is written into `public/anim/`

### 3. Video-agent layer

The site includes a per-video chat system:

- Frontend chat UI: `src/components/VideoChatPanel.jsx`
- Astro API bridge: `src/pages/api/video-agent/[videoId].ts`
- Server-side client: `src/lib/videoAgentClient.ts`
- Python backend service: `copilot_video_agent_server.py`

Flow:

1. User opens chat from a video
2. Frontend sends requests to `/api/video-agent/:videoId`
3. Astro route builds context and proxies to the Python service
4. Python service talks to the Copilot CLI backend
5. Frontend polls for streamed output until the job finishes

## Main entry points

### Frontend

- `package.json`
  - `npm run dev` -> starts Astro dev server
  - `npm run build` -> production build
  - `npm run preview` -> preview built app
- `src/pages/index.astro`
  - homepage route for `/`
- `src/layouts/MainLayout.astro`
  - shared top-level shell for the site
- `src/layouts/LessonLayout.astro`
  - lesson page shell with headings/TOC support

### Backend / services

- `copilot_video_agent_server.py`
  - FastAPI service entry point
  - starts with `poetry run python copilot_video_agent_server.py`
- `anim/video_dsl/cli.py`
  - CLI entry for validating or rendering declarative video specs
  - also exposed via Poetry as `gen-vid`

## Important folders

| Folder | Purpose |
| --- | --- |
| `src/pages/` | Astro routes: homepage, lessons, appendices, API routes |
| `src/components/` | Interactive UI components like `MiniRepl`, `VideoPlayer`, `VideoChatPanel` |
| `src/layouts/` | Shared page shells |
| `src/lib/` | Server-side helpers such as the video-agent client |
| `public/` | Static web assets served directly |
| `public/anim/` | Rendered videos, captions, audio, changelogs, voiceovers |
| `public/analysis/` | Published audio-analysis comparison assets |
| `anim/` | Manim scenes, DSL, render helpers, specs |
| `scripts/` | Utility scripts including Strudel audio export |
| `tests/e2e/` | Playwright tests |
| `docs/` | Supporting documentation for workflows and design decisions |

## Recommended files to read first

Read these in roughly this order:

1. `README.md`
2. `package.json`
3. `src/pages/index.astro`
4. `src/layouts/MainLayout.astro`
5. `src/layouts/LessonLayout.astro`
6. `src/pages/lesson-01-groove.mdx`
7. `src/components/MiniRepl.jsx`
8. `src/components/VideoPlayer.astro`
9. `src/components/VideoChatPanel.jsx`
10. `src/pages/api/video-agent/[videoId].ts`
11. `src/lib/videoAgentClient.ts`
12. `copilot_video_agent_server.py`
13. `anim/video_dsl/models.py`
14. `anim/video_dsl/runtime.py`
15. `anim/video_dsl/cli.py`

For appendix-sound work specifically, read:

1. `src/pages/appendix-sounds.mdx`
2. `VIOLIN_SYNTHESIS_CONTEXT_HANDOFF.md`
3. `public/analysis/appendix-sounds/pair_metrics.json`
4. `scripts/export_strudel_audio.mjs`

## Local setup

### Minimum frontend setup

Prerequisites:

- Node.js 18+
- npm
- git

Commands:

```bash
cd /path/to/music-course
npm install
cp .env.example .env
npm run dev
```

Then open:

- `http://localhost:4321`

### Production-style local run

```bash
npm run build
npm run preview
```

### Python / animation / video-agent setup

Prerequisites:

- Python 3.12
- Poetry
- ffmpeg / ffprobe
- Manim dependencies

Python dependencies are defined in `pyproject.toml`.

Install:

```bash
poetry install --with dev
```

### Run the video-agent server

```bash
cd /path/to/music-course
poetry run python copilot_video_agent_server.py
```

## Environment variables

From `.env.example`:

```bash
COPILOT_AGENT_URL=http://127.0.0.1:9915
VIDEO_AGENT_API_KEY=your-secure-api-key-here
ASTRO_HMR_PORT=443
ASTRO_HMR_PROTOCOL=wss
```

Notes:

- `COPILOT_AGENT_URL` is the backend endpoint the Astro API routes proxy to
- `VIDEO_AGENT_API_KEY` is optional; empty disables auth
- `ASTRO_HMR_*` is only needed for special proxied/remote dev setups

Additional useful video-agent env vars from docs:

- `COPILOT_CLI_PATH`
- `COPILOT_TIMEOUT_SECONDS`
- `COPILOT_AGENT_PORT`

## Important scripts and commands

### npm scripts

Defined in `package.json`:

- `npm run dev`
- `npm run start`
- `npm run build`
- `npm run preview`
- `npm run test:e2e`
- `npm run export:audio`

### Audio export

Strudel audio export uses:

- `scripts/export_strudel_audio.mjs`

Example:

```bash
npm run export:audio -- --mode js --pattern '...' --cps 0.9 --cycles 4 --out out.wav
```

### Render a declarative video spec

Typical command:

```bash
cd /path/to/music-course/anim
python -m video_dsl.cli specs/<spec_file>.py \
  --render --media-dir ../public/anim --use-wrapper -q l --disable-caching
```

### Docker

```bash
docker compose build
docker compose up -d
```

This is useful for full-stack or deployment-style testing.

## How lesson content is structured

Lesson pages are MDX files under `src/pages/`.

Typical lesson pattern:

- imports `MiniRepl`, `Box`, `VideoPlayer`
- mixes explanatory prose with runnable Strudel snippets
- embeds rendered video assets from `/anim/videos/...`

Representative file:

- `src/pages/lesson-01-groove.mdx`

## Key frontend modules

### `src/components/MiniRepl.jsx`

The main interactive Strudel editor/player.

Responsibilities:

- loads Strudel modules dynamically
- initializes audio on first user interaction
- renders the editor UI
- evaluates and plays Strudel code
- optionally draws punchcards / claviature

It depends on:

- `src/components/prebake.js`
- `src/components/util.js`
- Strudel packages

### `src/components/prebake.js`

Registers only synth sounds during startup. This is important because the project intentionally avoids some remote sample fetches in restricted environments.

### `src/components/util.js`

Loads Strudel modules dynamically and injects their exports into the evaluation scope.

### `src/components/VideoPlayer.astro`

Wraps the HTML video element and adds:

- caption handling
- optional subtitle track detection
- changelog display
- the `VideoChatPanel` integration

### `src/components/UnifiedSidebar.astro`

Combines lesson navigation and page TOC in the left sidebar.

## Key backend / service modules

### `src/pages/api/video-agent/[videoId].ts`

Astro API bridge for:

- starting a video-agent job
- polling job output
- resetting a session

It also injects a strong system prompt describing video-editing rules.

### `src/lib/videoAgentClient.ts`

Handles:

- talking to the remote/local video-agent server
- starting jobs
- polling output
- session/reset handling
- timeout behavior

### `copilot_video_agent_server.py`

FastAPI service that:

- loads `.env`
- validates optional API keys
- exposes health/models/job endpoints
- manages per-video jobs and sessions
- delegates work to the Copilot/CLI backend

## Animation system internals

### `anim/video_dsl/models.py`

Defines the core data models:

- `Video`
- `Scene`
- `Audio`
- `AudioPlayback`
- `Visual`

### `anim/video_dsl/runtime.py`

Runs the declarative video specs:

- validates scenes
- sets up voiceover
- renders each scene
- handles timed audio playback
- executes visual actions

### `anim/video_dsl/cli.py`

Validates spec files and optionally renders them with Manim.

## Known pain points and important decisions

### Project-wide

- Animation rendering/testing is a major bottleneck
- Some video-chat rough edges remain
- Audio export in Node/headless mode has limitations
- Docker builds can be slow for iteration

### Important decisions

- The site is split into **Astro/React frontend** and **Python/Manim production pipeline**
- Rendered assets live under `public/anim/` so the frontend can serve them directly
- The video-agent is proxied through Astro instead of exposing secrets to the browser
- The animation system is declarative by design

## Appendix-sounds onboarding

If you are working on the appendix sound area, this is the most important context.

### Goal of the appendix

The `appendix-sounds` page should:

1. teach synthesis from **basic waveforms**
2. avoid premade sample-based instrument shortcuts in `s()`
3. include a violin/cello section
4. show realistic bowed-string behavior progressively
5. publish original-vs-synth comparisons honestly

Main file:

- `src/pages/appendix-sounds.mdx`

### Core design decision

The project explicitly moved away from:

> “build one plausible violin patch”

and toward:

> “analyze real audio, derive behavior families, synthesize toward those behaviors, compare and iterate”

### Allowed synthesis framing

For this area, the page was rewritten to stay synthesis-first and waveform-based, using only:

- `sine`
- `triangle`
- `sawtooth`
- `square`

### Reference source

Main reference track:

- `static-rain-by-kenobix.mp3`

Important target regions in the handoff:

- `1:55-2:08`
- `2:10-2:13`
- `2:13-2:20`
- `3:00-3:15`

### Behavior families

The work now treats the targets as behavior families:

1. dark bowed bed
2. accented bow entry
3. repeated bowing / bow-hit impression
4. bright singing lead

This is better than forcing strict instrument labels too early.

### Analysis workflow used

The adopted workflow was:

1. trim excerpts from the MP3 with `ffmpeg`
2. analyze the resulting WAV clips with Python + NumPy + SciPy
3. measure:
   - attacks per second
   - active fraction
   - spectral centroid
   - rolloff
   - band energy ratios
4. design candidate Strudel patches
5. export candidate audio with `scripts/export_strudel_audio.mjs`
6. analyze the candidate renders the same way
7. compare original vs candidate numerically and visually
8. iterate

### Where the analysis outputs live

Published outputs:

- `public/analysis/appendix-sounds/`
- `public/analysis/appendix-sounds/pair_metrics.json`

Raw prior-session artifacts:

- `/root/.copilot/session-state/c2b79b9a-789e-40ad-b6e4-97e1bbe82997/files/violin-analysis/`
- `/root/.copilot/session-state/c2b79b9a-789e-40ad-b6e4-97e1bbe82997/files/comparisons/`
- `/root/.copilot/session-state/c2b79b9a-789e-40ad-b6e4-97e1bbe82997/files/exports/`
- `/root/.copilot/session-state/c2b79b9a-789e-40ad-b6e4-97e1bbe82997/files/exports/clean/`

Important note:

- The handoff documents **analysis artifacts and metrics**
- It does **not** appear to preserve a committed Python analysis script in the repo
- `summary.json` is a raw metrics snapshot for the extracted original clips
- `pair_metrics.json` is the published original-vs-candidate comparison summary

### What a new developer should know immediately

1. **One generic violin patch is not enough**
2. **Phrase behavior matters as much as timbre**
3. **Use paired audio + spectrogram comparison, not code intuition alone**
4. **The bright lead is the strongest current success**
5. **Dark bed, accented bow, and repeated bow still need work**
6. **Repeated bow likely needs layered articulation plus continuous body/noise behavior**

### Suggested next steps for appendix-sounds work

From the handoff, the best next directions are:

1. improve the weaker families:
   - dark bed
   - accented bow
   - repeated bow
2. treat the bright lead as the current baseline success case
3. work on **phrase structure first**, timbre second:
   - note durations
   - silence density
   - overlap strategy
4. consider cleaner or more isolated string-focused targets if possible

## Practical working advice

- Use `npm run dev` for fastest frontend iteration
- Use Docker mainly when you need deployment-style confirmation
- After Astro edits, rebuild/restart the container if you need the containerized site to reflect changes
- For appendix-sounds work, compare by **ear + metrics + spectrogram**
- Do not overclaim synthesis quality: the handoff stresses honest comparison

## Short mental model

This repo is:

- **a lesson website**
- **a media production system**
- **a Strudel experimentation environment**
- **an iterative analysis/synthesis workspace**, especially in the appendix-sounds area

If you only remember five files at first, remember these:

1. `README.md`
2. `src/pages/appendix-sounds.mdx`
3. `VIOLIN_SYNTHESIS_CONTEXT_HANDOFF.md`
4. `scripts/export_strudel_audio.mjs`
5. `public/analysis/appendix-sounds/pair_metrics.json`

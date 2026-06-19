# 🎵 Interactive Music Education Platform (public preview)

**Learn music through live coding with Strudel**

An interactive course teaching music fundamentals (rhythm, melody, harmony) through hands-on live coding. Built with **Astro + React** on the frontend and a **FastAPI + Manim** AI-assisted video-editing agent on the backend. Animations are inspired by 3Blue1Brown's approach to visual education.

> **Public preview note:** This is a scrubbed public copy of a personal side
> project, published with a fresh git history as a code sample. Secrets, the
> real video-agent API key, internal registry/host references, working-session
> notes, and the large rendered media tree (`public/anim/videos`, etc.) have
> been removed or git-ignored. It is published for code-reading, not as a
> one-command runnable build. Copy `.env.example` to `.env` and supply your own
> values to run locally.

## 🎯 What You'll Learn

- **Lesson 01**: Groove Fundamentals (rhythm, drums, layering)
- **Lesson 02**: Melodic Storytelling (pitch, scales, automation)
- **Lesson 03**: Harmony (chords, progressions, bass lines)
- **More coming soon!** (Structure, sampling, performance)

**No prerequisites required** - We explain everything from first principles!

## 🚀 Quick Start

```bash
# Install dependencies
npm install

# Start development server
npm run dev
# → http://localhost:4321

# Build for production
npm run build
```

## ✨ Features

- **180+ Interactive Examples** - Edit code and hear results instantly
- **Progressive Learning** - Build understanding step-by-step
- **Visual Animations** - See what's happening under the hood
- **Real-World Analogies** - Make abstract concepts concrete
- **Comprehensive Documentation** - 5,000+ lines of guides

## 📊 Status

- 3 complete lessons
- 45+ visual components
- 10 animation specs (several rendered)
- Astro/React frontend + FastAPI video-editing agent

See [`ROADMAP.md`](ROADMAP.md) for the planned timeline.

## 📚 Documentation

- **[ROADMAP.md](ROADMAP.md)** - Visual timeline and milestones
- **[QUICK_START.md](QUICK_START.md)** - Developer setup and contribution guide
- **[BACKLOG.md](BACKLOG.md)** - Outstanding work items
- **[docs/](docs/)** - Animation system, audio, REPL authoring, and video-agent guides

## 🎨 For Animation Creators

Create educational animations using our declarative DSL:

```bash
cd anim
python -m video_dsl.cli specs/lesson02_pitch_intro.py \
    --render --media-dir ../public/anim --use-wrapper -q l
```

See:
- [`anim/README.md`](anim/README.md) - Animation DSL overview
- [`anim/IMPLEMENTATION_GUIDE.md`](anim/IMPLEMENTATION_GUIDE.md) - Technical details
- [`anim/RENDERING_INSTRUCTIONS.md`](anim/RENDERING_INSTRUCTIONS.md) - How to render scenes

---

## How to use this repo

Lessons are authored as MDX pages under `src/pages/` and rendered by the Astro
site. Each page embeds live, editable Strudel REPL examples you can run in the
browser.

| Page | Focus |
| --- | --- |
| `src/pages/lesson-01-groove.mdx` | Pulse, metering, syncopation, shuffle feels |
| `src/pages/lesson-02-sound-lab.mdx` | Sound design and synthesis |
| `src/pages/lesson-03-melody.mdx` | Scales, melodies, generative variation |
| `src/pages/lesson-04-harmony.mdx` | Chords, circle of fifths, layered harmony |
| `src/pages/lesson-appendix-tuning.mdx` | Tuning systems and temperament |

> **Tip:** Lessons reference Strudel internals from the upstream
> [Strudel](https://strudel.cc) project. Use the hyperlinks in each lesson to
> dive into the original documentation or implementation.

## Prerequisites

- Familiarity with rhythmic counting (quarter notes, eighth notes) and basic harmonic terminology.
- A modern browser with web audio support.
- Headphones or monitors.

## Suggested study path

1. Work through the lessons in order at least once.
2. After lesson 3, start recording short clips of your experiments.
3. By lesson 6, assemble a 15-minute DJ set using the Strudel REPL plus your favorite controller.

## Docker deployment

A multi-stage Dockerfile builds the Astro site and serves it with nginx. The accompanying `docker-compose.yml` maps `./public/anim/videos` into the running container so new animation renders are available immediately without rebuilding the image.

```bash
docker compose build
docker compose up -d
```

The site is available at http://localhost:8080 by default. Adjust the published port or change the bind mount path inside `docker-compose.yml` if your video renders live elsewhere.

### Rendering animations

Manim renders now go directly into the Astro-facing tree so the site can stream the latest videos without manual copying. Run scenes from `anim/` like this:

```bash
cd anim
poetry run manim -ql --disable_caching --media_dir ../public/anim lesson01_reference_morph.py LinearToCircularMorph
```

That command writes `LinearToCircularMorph.mp4` to `public/anim/videos/lesson01_reference_morph/480p15/`, along with the matching `.srt`. Use `-qm` or `-qh` for higher quality—just keep the `--media_dir ../public/anim` flag so outputs stay in `public/anim/**`.

If renders threaten to OOM your machine, use the provided wrapper which caps memory via `prlimit`/`ulimit` (default 8 GB, override with `MANIM_MAX_MEM_MB=6144` etc.):

```bash
cd anim
./run_manim_with_limit.sh --media_dir ../public/anim -ql --disable_caching lesson01_reference_linear.py ReferenceLinear
```

Happy live coding!

## Copilot Video Agent

Local editing workflows include a per-video chat agent (FastAPI server wrapping
a Copilot-style coding model that edits Manim animation specs). Start the Python
server and expose it at `http://127.0.0.1:9915` (configure via `.env`).

```bash
poetry run python copilot_video_agent_server.py
```

The Astro frontend streams chat requests to this endpoint; update `COPILOT_AGENT_URL` in `.env` if you host it elsewhere.

### API Key Authentication

To prevent unauthorized access to the LLM agent, configure an API key in the `.env` file:

```bash
# .env
VIDEO_AGENT_API_KEY=your-secure-random-key
```

The server automatically loads this configuration on startup.

When an API key is configured:
- Users will be prompted to enter it on first use
- The key is stored in browser localStorage
- All requests to the agent require the key

To generate a secure key:
```bash
openssl rand -hex 32
```

**Note:** If `VIDEO_AGENT_API_KEY` is not set, authentication is disabled and the agent is publicly accessible.

See [docs/video-agent-api-key.md](docs/video-agent-api-key.md) for detailed configuration and security considerations.

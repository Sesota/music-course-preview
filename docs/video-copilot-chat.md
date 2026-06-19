# Video Copilot Chat Feature

## Purpose

The **Video Copilot Chat** widget lets lesson authors ask Copilot to inspect or rerender a specific animation directly from the lesson page. Each `<VideoPlayer>` embeds `<VideoChatPanel>`, which:

1. Derives a deterministic `videoKey` (folder + filename) from the video source.
2. Persists the user’s prompt and the agent output per video so conversations survive reloads.
3. Talks to `copilot_video_agent_server.py`, which proxies requests to the `copilot-retry` CLI wrapper.

## Request Flow

1. **Front-end prompt** — `VideoChatPanel` sends the user message plus `videoSrc` to `POST /api/video-agent/{videoKey}`.
2. **Server job start** — the server launches `copilot-retry.py` (cwd now forced to `/path/to/music-course`) with the right proxy/model flags, captures the Copilot logs, and persists snapshots under `data/video_sessions/`.
3. **Polling** — the panel polls `GET /api/video-agent/{videoKey}?cursor=N` until the job finishes, streaming any additional stdout.
4. **Reset** — `DELETE /api/video-agent/{videoKey}` cancels the job and clears the persisted session for that video only.

## Rendering Pipeline

The Copilot job can decide to run a render command. If the CLI output contains a canonical `python -m video_dsl.cli … --render` line, the server executes it under `anim/` so the resulting media lands in `public/anim/videos/{spec}/{quality}`. That keeps rerenders consistent with the declarative video specs.

## Known Issues & Follow-Ups

| # | Description | Status | Notes |
|---|-------------|--------|-------|
| 1 | **Collapse raw system logs in the UI.** `copilot-retry.py` currently streams every CLI line verbatim, and the frontend cannot distinguish “log spam” from real agent responses. | ⏳ TODO | Have `copilot-retry.py` mark log sections (e.g., JSON envelope) so the client can tuck them under a collapsible “Logs” disclosure. |
| 2 | **Append video context before invoking Copilot.** Copilot does not automatically know which spec we’re targeting. | ⏳ TODO | Before dispatching, append a line like `the video spec in question: <spec-path>` so the model always receives the relevant file path. |
| 3 | **Guarantee follow-up prompts reuse Copilot session IDs.** Today the next prompt starts a fresh job unless the user manually resumes. | ⏳ TODO | Pipe each subsequent user message into the existing `session_id` exposed by the CLI so multi-turn conversations (e.g., permission confirmations) succeed. |
| 4 | **Run Copilot from the repo root.** Some commands assumed `/path/to/music-course`; this caused relative-path failures. | ✅ Done | `copilot_video_agent_server.py` now launches `copilot-retry.py` with `cwd=/path/to/music-course` and ensures the PATH includes the NVM Node bin directory. |
| 5 | **Show the user’s prompt inside the chat history.** Previously restored conversations displayed only the agent output. | ✅ Done | The API now returns `prompt`, and the panel injects the restored user bubble before showing the agent response. |


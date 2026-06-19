# Video-Agent Wrapper Integration Plan

**Date:** 2025-12-04  
**Owner:** Music Course Platform  
**Goal:** Enable per-video chat sessions powered by the Copilot agent wrapper already used in the KPI and Trade projects, so lesson editors can iterate on animations and scripts directly from the web UI.

---

## 1. Problem & Success Criteria

| Need | Description | Success Metric |
| --- | --- | --- |
| Faster edit loop | Editors currently need terminal access to query Copilot about a video; that workflow blocks rapid iteration when reviewing renders. | Chat dialog available beside every embedded video, with round-trip time comparable to using Copilot CLI directly. |
| Video-scoped context | Each video needs its own persistent conversation so Copilot responses stay relevant to that render. | Session ID per video filename is preserved until the user explicitly refreshes the chat. |
| Visual QA shortcuts | Editors should be able to refresh the render reference from the same dialog. | Buttons allow resetting the Copilot session and reloading the video source without leaving the page. |

---

## 2. Key Requirements

1. **Chat launcher near each `<VideoPlayer>`** that opens a floating panel. The panel is unique per video source path.
2. **Session management**
   - First chat message for a video creates a Copilot session via the wrapper server, storing the returned session ID.
   - Subsequent prompts reuse the same session until the user taps "Refresh Chat".
3. **Streaming replies**
   - Chat UI shows token-level streaming (progressive text) instead of waiting for the full response.
   - Streaming must tolerate partial chunks and surface errors in-line.
4. **Refresh controls**
   - `Reset Chat`: clears the session server-side and empties the local transcript.
   - `Reload Video`: re-fetches the `<video>` source (cache-busting query param) so editors can see the latest render.
5. **Backend parity with KPI/Trade wrappers**
   - Use the same Copilot agent server contract (`POST /process` orchestration) but expose it via an Astro API route tailored to the music-course FE.
   - All secrets (agent URL, API keys) live in environment variables, not bundled client-side.
6. **Audit trail / logging**
   - Server logs each prompt + session ID for debugging.
   - Non-PII metadata only; prompt content is not persisted beyond transient logging.

---

## 3. Proposed Architecture

```mermaid
graph TD
    A[VideoPlayer component] -->|opens| B(VideoChatPanel React island)
    B -->|POST prompt| C(/api/video-agent/:videoId)
    C -->|proxy| D[Copilot Agent Server]
    D -->|stream JSONL| C -->|stream text| B
    B -->|Reset| C
    B -->|Reload video| A
```

### Components

| Layer | Responsibility |
| --- | --- |
| `src/lib/copilotAgentClient.ts` | Shared server-side helper. Handles HTTP calls to the external Copilot wrapper (`COPILOT_AGENT_URL`), session caching, and streaming parsing. |
| `src/pages/api/video-agent/[videoId].ts` | Astro API route exposing POST (send prompt) + DELETE (reset session). Streams text back to the browser using `ReadableStream`. |
| `src/components/VideoChatPanel.jsx` | React client component rendered beside each video. Manages chat state, streaming UI, buttons, and video reloads. |
| `src/components/VideoPlayer.astro` | Wraps the existing `<video>` element and embeds `VideoChatPanel` for each video source. |

### Session Strategy

- Video key: normalized source path (e.g., `/anim/videos/lesson01_reference_linear.mp4`).
- Server maintains an in-memory `Map<string, CopilotSession>` storing session IDs + timestamps.
- `POST` payload can include `resetSession` to force new session creation.
- `DELETE` clears the entry immediately.

### Streaming Format

- External agent wrapper returns JSONL (each line is a JSON chunk) or plain text.
- Our API route converts remote response into UTF-8 text chunks and streams via `new ReadableStream` for compatibility with `fetch` streaming readers in the browser.

---

## 4. API Surface

| Method | Path | Body | Response |
| --- | --- | --- | --- |
| `POST` | `/api/video-agent/[videoId]` | `{ prompt: string, videoSrc: string, resetSession?: boolean }` | `text/event-stream`-style chunked plain text (Copilot reply). Includes `x-session-id` header for debugging. |
| `DELETE` | `/api/video-agent/[videoId]` | _none_ | `204 No Content` (session cleared). |

HTTP status codes:
- `200`: success + streaming body.
- `400`: missing prompt or video ID.
- `502`: Copilot agent server unavailable / error.
- `504`: timeout.

---

## 5. Front-End UX

1. **Launcher Button**
   - Text: `💬 Chat about this video`
   - Sits under the caption.
2. **Panel Behavior**
   - Drawer anchored to bottom-right of the viewport.
   - Displays message bubbles (user + agent) with timestamps.
   - Shows spinner when awaiting response; handles streaming text with typing indicator.
3. **Controls**
   - Input box + Send button.
   - Secondary buttons: `Reset Chat` (clears local + server state) and `Reload Video` (forces `<video>` element to reload `src` with cache-busting query string).
4. **Empty State**
   - Friendly copy explaining that prompts are scoped to the active video.
5. **Error Reporting**
   - Inline toast or banner within panel when API returns error; allow retry without losing transcript unless reset is requested.

---

## 6. Implementation Steps

1. **Backend Foundations**
   - [ ] Define env vars (`COPILOT_AGENT_URL`, `COPILOT_AGENT_API_KEY?`).
   - [ ] Add `src/lib/copilotAgentClient.ts` with session cache + proxy logic.
   - [ ] Create API route `src/pages/api/video-agent/[videoId].ts` supporting POST + DELETE with streaming.
2. **Frontend Components**
   - [ ] Build `VideoChatPanel.jsx` (React, `client:idle`) with local state (messages, streaming text, panel visibility, errors).
   - [ ] Update `VideoPlayer.astro` to render `VideoChatPanel` and pass `videoId`, `videoSrc`, and `caption`.
3. **UX Polish**
   - [ ] Basic styling (Tailwind or scoped CSS module) consistent with existing design system.
   - [ ] Add focus management + keyboard submit.
4. **Docs & Ops**
   - [ ] Document setup in README (how to run local Copilot agent, required env variables).
   - [ ] Add troubleshooting section referencing KPI/Trade quickstarts.

---

## 7. Open Questions / Risks

1. **Agent API Contract**: KPI/Trade servers expose `/process` expecting a work-item payload, not freeform prompts. Need confirmation or a lighter-weight endpoint (e.g., `/chat`) tailored to video discussions.
2. **Session Persistence**: In-memory cache works for single-node dev deployments. For production, we may need Redis or another shared store if Astro runs in a multi-instance environment.
3. **Authentication**: Do we need to gate the chat to logged-in editors? Current site has no auth—should these endpoints be behind basic auth or require a secret header?
4. **Rate Limits**: Copilot CLI has concurrency limits. Need safeguards (debounce send button, limit outstanding requests per session).
5. **Video reload semantics**: Some browsers aggressively cache `.mp4`s even with query params. If that causes stale renders, consider HEAD checks against the filesystem hash.

---

## 8. Next Actions

1. Answer open questions (especially API contract for the Copilot server) or implement a thin wrapper translating `{ prompt, videoId }` into the `/process` schema used elsewhere.
2. Proceed with Step 1 backend foundations (scaffold client + API route) while stubbing the downstream call so FE can integrate.
3. Iterate on FE once backend endpoint returns mock streaming data.

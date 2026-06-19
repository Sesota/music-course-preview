# Copilot Video Agent Server

This FastAPI microservice wraps the GitHub Copilot CLI so each lesson video can have a dedicated chat session. The frontend never calls the CLI directly—it hits `/api/video-agent/[videoId]`, which proxies requests to this server.

## Requirements

- GitHub Copilot CLI installed on the host (defaults to `~/.vscode-server/data/User/globalStorage/github.copilot-chat/copilotCli/copilot`).
- Python 3.12 with Poetry dependencies installed:

```bash
poetry install --with dev
```

## Running the Server

```bash
cd /path/to/music-course
poetry run python copilot_video_agent_server.py
```

Environment variables:

| Variable | Default | Description |
| --- | --- | --- |
| `COPILOT_AGENT_URL` | `http://127.0.0.1:9915` | Frontend proxy target (already prefilled in `.env`) |
| `COPILOT_CLI_PATH` | `~/.vscode-server/.../copilot` | Path to the Copilot CLI binary |
| `COPILOT_TIMEOUT_SECONDS` | `180` | Max time to wait for CLI responses |
| `COPILOT_AGENT_PORT` | `9915` | HTTP port exposed by the FastAPI app |

Copy `.env.example` to `.env` (already committed for local dev) if you need to change the agent URL or run multiple servers.

The server exposes:

- `GET /health` → returns CLI status/path.
- `POST /chat` → body `{ prompt, video_id, video_src, session_id? }`, streams raw Copilot output and returns `X-Session-Id` header so clients can resume conversations via `--resume`.
- `DELETE /chat/{video_id}` → clears cached session metadata for the given video.

## Session Behavior

- First prompt runs `copilot --allow-all-tools -p "..."` with no resume flag.
- Subsequent prompts reuse the returned `session_id` via `--resume <session>` for continuity.
- If Copilot returns a new session identifier, it replaces the cached value for that video ID automatically.

## Troubleshooting

- **Missing CLI**: `/health` will report `copilot_cli_missing`. Install via `npm install -g @github/copilot-cli` and sign in (`copilot auth login`).
- **Timeouts**: Increase `COPILOT_TIMEOUT_SECONDS` if prompts take longer than 3 minutes.
- **Streaming errors**: Client log should include the HTTP 502 body from Copilot stderr; review `/tmp/copilot_video_agent.log` (if using `nohup ... > log 2>&1 &`).

## Example nohup Invocation

```bash
nohup poetry run python copilot_video_agent_server.py \
  > /tmp/copilot_video_agent.log 2>&1 &
echo $! > /tmp/copilot_video_agent.pid
```

Stop the server with:

```bash
kill $(cat /tmp/copilot_video_agent.pid)
```

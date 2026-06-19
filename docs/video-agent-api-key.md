# Video Agent API Key Authentication

## Overview

The video agent server now supports API key authentication to prevent unauthorized access to the LLM agent. The API key is configured on the server and validated for every request.

## Configuration

### Server-Side (Python/FastAPI)

The server automatically reads configuration from a `.env` file in the project root.

Create or edit `.env` file:

```bash
# .env
VIDEO_AGENT_API_KEY=your-secure-random-key
```

**Important:** 
- The server automatically loads `.env` on startup using `python-dotenv`
- If `VIDEO_AGENT_API_KEY` is empty or not set, authentication is **disabled**
- Generate a strong random key: `openssl rand -hex 32`
- `.env` is already in `.gitignore` - never commit API keys!

**Alternative:** You can still use environment variables:
```bash
export VIDEO_AGENT_API_KEY="your-secure-random-key"
```

### Client-Side (Frontend)

The API key is stored in the browser's `localStorage` and sent with each request.

#### First-Time Setup

1. User clicks "Chat about this video"
2. If no API key is stored, a prompt appears
3. User enters the API key (same as server's `VIDEO_AGENT_API_KEY`)
4. Key is saved to `localStorage` and used for all future requests

#### Managing API Keys

- **View status**: 🔑 icon appears in chat header when key is configured
- **Change key**: Click 🔑 icon → enter new key
- **Remove key**: Click "Clear Saved Key" in the prompt

## Security Considerations

### ✅ Good Practices

- Generate strong random keys (32+ characters)
- Rotate keys periodically
- Don't commit keys to version control
- Use HTTPS in production to encrypt transmission

### ⚠️ Limitations

- Client-side storage means users can see/copy the key
- This prevents casual abuse, not determined attackers
- For production, consider:
  - User authentication (OAuth, JWT)
  - Rate limiting per user/IP
  - Usage quotas
  - Backend session tokens

## API Usage

### Request Headers

All authenticated endpoints accept API keys via:

1. **X-API-Key header** (recommended):
   ```
   X-API-Key: your-api-key
   ```

2. **Authorization header** (alternative):
   ```
   Authorization: Bearer your-api-key
   ```

### Protected Endpoints

- `POST /chat` - Schedule a Copilot job (poll for output via GET)
- `POST /api/video-agent/{videoId}` - Schedule a Copilot job for that lesson video
- `GET /api/video-agent/{videoId}?cursor=...` - Poll stdout + completion status
- `DELETE /chat/{videoId}` - Reset session
- `DELETE /api/video-agent/{videoId}` - Reset session + cancel running job

### Public Endpoint

- `GET /health` - Health check (no auth required)

## Error Responses

### 401 Unauthorized
```json
{
  "detail": "API key required"
}
```

**Cause:** No API key provided in request headers.

### 403 Forbidden
```json
{
  "detail": "Invalid API key"
}
```

**Cause:** API key doesn't match server's `VIDEO_AGENT_API_KEY`.

## Testing

### Test with curl

```bash
# 1) Start a job
curl -X POST http://localhost:9915/api/video-agent/lesson01_cycle_clock \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-api-key" \
  -d '{"prompt":"fix timing drift","video_src":"/anim/videos/lesson01_cycle_clock","resetSession":false}'

# 2) Poll for stdout (repeat until `"finished": true`)
curl "http://localhost:9915/api/video-agent/lesson01_cycle_clock?cursor=0" \
  -H "X-API-Key: your-api-key"
```

### Test without authentication

To disable authentication entirely:

**Option 1: Remove from .env file**
```bash
# Comment out or remove the line in .env
# VIDEO_AGENT_API_KEY=...
```

**Option 2: Set to empty string**
```bash
# In .env file
VIDEO_AGENT_API_KEY=

# Or as environment variable
export VIDEO_AGENT_API_KEY=""
```

## Implementation Details

### Backend Flow

1. Request arrives at FastAPI endpoint
2. `verify_api_key()` middleware checks headers
3. If `VIDEO_AGENT_API_KEY` is set:
   - Extract key from `X-API-Key` or `Authorization` header
   - Compare with server key
   - Return 401/403 if missing/invalid
4. If `VIDEO_AGENT_API_KEY` is empty: skip validation

### Frontend Flow

1. Component loads → check `localStorage.getItem("videoAgentApiKey")`
2. User sends message → include `apiKey` in request body
3. Astro API route → forward key in `X-API-Key` header to backend
4. Backend validates → returns response or error
5. If 401/403 → show API key prompt

### Storage Location

- **Browser**: `localStorage.videoAgentApiKey`
- **Server**: Environment variable `VIDEO_AGENT_API_KEY`

## Migration Guide

### Upgrading Existing Installations

**No breaking changes!** API key authentication is optional:

1. **Without API key** (default): System works as before
2. **With API key**: Add `VIDEO_AGENT_API_KEY` to server environment

### User Experience

- Existing users: Continue using normally (if auth disabled)
- New users with auth enabled: One-time API key prompt
- API key persists across sessions (stored in browser)

## Troubleshooting

### "API key required" error

**Solution:** Enter the API key when prompted. Get it from your admin/deployment environment.

### "Invalid API key" error

**Solution:** 
1. Check that you're using the correct key (matches server's `VIDEO_AGENT_API_KEY`)
2. Clear saved key and re-enter
3. Ask admin to verify server configuration

### API key prompt keeps appearing

**Solution:**
1. Check browser console for localStorage errors
2. Ensure localStorage is enabled (not private/incognito mode)
3. Verify server is actually accepting the key (check server logs)

### Server says "API key required" but I don't want authentication

**Solution:** Edit `.env` file and remove or comment out the key:
```bash
# .env
# VIDEO_AGENT_API_KEY=your-key
```

Or set to empty:
```bash
# .env
VIDEO_AGENT_API_KEY=
```

Restart the server.

## Future Enhancements

Potential improvements for production deployments:

- [ ] User authentication (OAuth/JWT)
- [ ] Per-user API keys with usage tracking
- [ ] Rate limiting by IP/user
- [ ] API key rotation mechanism
- [ ] Admin dashboard for key management
- [ ] Audit logs for API access
- [ ] Expiring keys (TTL)
- [ ] IP whitelisting

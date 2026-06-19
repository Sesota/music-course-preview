# Video Agent API Key - Quick Start Guide

## 5-Minute Setup

### Step 1: Generate API Key (Server Admin)

```bash
# Generate a secure random key
openssl rand -hex 32
# Output: 8f3a2b1c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b1c2d3e4f5a6b7c8d9e0f1a
```

### Step 2: Configure Server

Create or edit `.env` file in the project root:

```bash
# .env
VIDEO_AGENT_API_KEY=8f3a2b1c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b1c2d3e4f5a6b7c8d9e0f1a
```

**Note:** The server automatically loads `.env` using `python-dotenv`.

### Step 3: Start Server

```bash
poetry run python copilot_video_agent_server.py
```

### Step 4: Share Key with Users

Send the API key to authorized users via secure channel:
- Password manager (1Password, LastPass)
- Encrypted email
- Secure messaging (Signal, encrypted Slack)

**⚠️ Never commit API keys to version control!**

### Step 5: User Setup (One-Time)

1. Open the music course website
2. Click "💬 Chat about this video" on any lesson
3. Enter the API key when prompted
4. Click "Save API Key"
5. Done! The key is now stored in browser localStorage

## Testing Your Setup

### Quick Test

Open browser console and run:
```javascript
// Check if key is stored
localStorage.getItem('videoAgentApiKey')
```

### Full Test

1. Open any lesson with a video
2. Click chat button
3. Type a message
4. Click Send
5. If configured correctly, you should see agent response

## Troubleshooting

### "API key required" error

**Fix:** Enter the API key in the prompt that appears.

### "Invalid API key" error

**Fix:** Double-check you entered the exact key from `.env` file.

### Prompt keeps appearing

**Fix:** 
1. Check browser console for errors
2. Verify localStorage is enabled (not in private/incognito mode)
3. Try clearing and re-entering the key

### Disable authentication

To turn off API key requirement:

```bash
# Remove or comment out in .env file
# VIDEO_AGENT_API_KEY=
```

Or set to empty:
```bash
# In .env file
VIDEO_AGENT_API_KEY=
```

Restart the server and authentication will be disabled.

## Security Reminders

✅ **Do:**
- Generate strong random keys (32+ characters)
- Share keys via secure channels only
- Store keys in password managers
- Rotate keys periodically (quarterly recommended)
- Use HTTPS in production

❌ **Don't:**
- Commit keys to Git
- Share keys in plain text emails
- Use weak or guessable keys
- Share keys publicly
- Reuse keys across environments

## Advanced Configuration

### Auto-Reload (Host Service)

To have the systemd-hosted server restart automatically when you edit files:

1. Add `VIDEO_AGENT_AUTORELOAD=1` to `.env` **or** run `sudo ./scripts/enable_video_agent_autoreload.sh`
2. Restart the service once (`systemctl restart music-course-video-agent`)

The server will now watch the repo and hot-reload itself on code changes—perfect for rapid iteration.

### Multiple Keys (Future Enhancement)

Currently supports one server-wide key. For multiple users with separate keys:
1. Implement user authentication
2. Use database to store per-user keys
3. Add admin interface for key management

See `docs/video-agent-api-key.md` for detailed enhancement roadmap.

### Production Deployment

Recommended additions for production:

```bash
# Rate limiting (add to nginx/traefik)
limit_req_zone $binary_remote_addr zone=video_agent:10m rate=10r/m;

# HTTPS only
# Reverse proxy should enforce HTTPS and forward to localhost:9915

# Monitoring
# Log all API requests with timestamps
# Alert on authentication failures
```

## Support

- **Full Documentation**: `docs/video-agent-api-key.md`
- **Implementation Details**: `CHANGELOG_API_KEY.md`
- **Test Script**: `test_api_key.sh`

---

**Setup complete!** Users can now chat with the video agent securely. 🎉

#!/bin/bash

# Test script for API key authentication

echo "🧪 Testing Video Agent API Key Authentication"
echo "=============================================="
echo ""

# Create temporary .env file for testing
echo "Creating test .env file..."
cat > .env.test << EOF
VIDEO_AGENT_API_KEY=test-api-key-12345
COPILOT_CLI_PATH=/usr/bin/true
EOF

# Backup existing .env if it exists
if [ -f .env ]; then
  mv .env .env.backup
fi

# Use test .env
mv .env.test .env

# Start server in background
echo "Starting video agent server (will load .env automatically)..."
python3 copilot_video_agent_server.py &
SERVER_PID=$!

# Wait for server to start
sleep 3

BASE_URL="http://localhost:9915"

echo ""
echo "Test 1: Health check (no auth required)"
curl -s "$BASE_URL/health" | python3 -m json.tool
echo ""

echo "Test 2: POST /chat without API key (should fail with 401)"
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" -X POST "$BASE_URL/chat" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "test", "video_id": "test", "video_src": "test.mp4"}')
if [ "$HTTP_CODE" = "401" ]; then
  echo "✓ Correctly rejected request without API key (401)"
else
  echo "✗ Expected 401, got $HTTP_CODE"
fi
echo ""

echo "Test 3: POST /chat with wrong API key (should fail with 403)"
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" -X POST "$BASE_URL/chat" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: wrong-key" \
  -d '{"prompt": "test", "video_id": "test", "video_src": "test.mp4"}')
if [ "$HTTP_CODE" = "403" ]; then
  echo "✓ Correctly rejected request with wrong API key (403)"
else
  echo "✗ Expected 403, got $HTTP_CODE"
fi
echo ""

echo "Test 4: POST /chat with correct API key (should succeed or fail gracefully)"
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" -X POST "$BASE_URL/chat" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: test-api-key-12345" \
  -d '{"prompt": "test", "video_id": "test", "video_src": "test.mp4"}')
# Should be 200 or 503 (copilot not available) but NOT 401/403
if [ "$HTTP_CODE" = "401" ] || [ "$HTTP_CODE" = "403" ]; then
  echo "✗ Request rejected despite correct API key ($HTTP_CODE)"
else
  echo "✓ API key accepted (HTTP $HTTP_CODE)"
fi
echo ""

echo "Test 5: DELETE /chat/{id} without API key (should fail with 401)"
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" -X DELETE "$BASE_URL/chat/test-video")
if [ "$HTTP_CODE" = "401" ]; then
  echo "✓ Correctly rejected DELETE without API key (401)"
else
  echo "✗ Expected 401, got $HTTP_CODE"
fi
echo ""

echo "Test 6: DELETE /chat/{id} with correct API key"
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" -X DELETE "$BASE_URL/chat/test-video" \
  -H "X-API-Key: test-api-key-12345")
if [ "$HTTP_CODE" = "401" ] || [ "$HTTP_CODE" = "403" ]; then
  echo "✗ Request rejected despite correct API key ($HTTP_CODE)"
else
  echo "✓ API key accepted for DELETE (HTTP $HTTP_CODE)"
fi
echo ""

# Cleanup
kill $SERVER_PID 2>/dev/null
wait $SERVER_PID 2>/dev/null

# Restore original .env
rm -f .env
if [ -f .env.backup ]; then
  mv .env.backup .env
  echo "Restored original .env file"
fi

echo "=============================================="
echo "✅ API Key authentication tests complete"

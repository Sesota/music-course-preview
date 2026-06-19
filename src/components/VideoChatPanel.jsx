import { useEffect, useId, useMemo, useRef, useState } from "react";
import "./video-chat-panel.css";

function formatTime(timestamp) {
  const date = new Date(timestamp);
  return date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}

function normalizeVideoKey(videoId, fallback) {
  return videoId && videoId.length > 0 ? videoId : fallback;
}

/**
 * Extract a clean video ID from a video source path.
  * Converts /anim/videos/lesson01_cycle_clock/480p15/Lesson01CycleClockScene.mp4?v=20251202-1215
  * to lesson01_cycle_clock__lesson01cycleclockscene
  */
function extractVideoId(videoSrc) {
  if (!videoSrc) return "unknown";

  const pathOnly = videoSrc.split("?")[0];
  const folderMatch = pathOnly.match(/\/anim\/videos\/([^/]+)/i);
  const folderSlug =
    folderMatch && folderMatch[1]
      ? folderMatch[1].toLowerCase().replace(/[^a-z0-9_-]/g, "-")
      : "";

  const rawFilename = pathOnly.split("/").pop() ?? "";
  const baseName = rawFilename.replace(/\.(mp4|webm|mov)$/i, "");
  const fileSlug = baseName
    .toLowerCase()
    .replace(/[^a-z0-9_-]/g, "-")
    .replace(/^-+|-+$/g, "");

  if (folderSlug && fileSlug) {
    return `${folderSlug}__${fileSlug}`;
  }

  return folderSlug || fileSlug || "unknown";
}

function parseToolCalls(content) {
  if (!content) return { text: "", toolCalls: [] };
  const regex = /\[\[TOOLCALL\]\]([\s\S]*?)\[\[\/TOOLCALL\]\]/g;
  const toolCalls = [];
  let text = "";
  let lastIndex = 0;
  let match;
  while ((match = regex.exec(content)) !== null) {
    text += content.slice(lastIndex, match.index);
    lastIndex = regex.lastIndex;
    try {
      const parsed = JSON.parse(match[1]);
      toolCalls.push(parsed);
    } catch (err) {
      console.warn("Failed to parse tool call payload", err);
    }
  }
  text += content.slice(lastIndex);

  if (toolCalls.length === 0) {
    const legacyRegex = /^(🔧|✅)\s+`([^`]+)`(?:\s+complete)?/gm;
    let legacyMatch;
    while ((legacyMatch = legacyRegex.exec(content)) !== null) {
      toolCalls.push({
        tool: legacyMatch[2],
        phase: legacyMatch[1] === "✅" ? "complete" : "start",
        summary: "",
        details: {},
      });
    }
  }

  return { text: text.trim(), toolCalls };
}

export default function VideoChatPanel({
  videoId,
  videoSrc,
  videoDomId,
  caption,
}) {
  const [isOpen, setIsOpen] = useState(false);
  const [inputValue, setInputValue] = useState("");
  const [messages, setMessages] = useState([]);
  const [isStreaming, setIsStreaming] = useState(false);
  const [error, setError] = useState(null);
  const [sessionVersion, setSessionVersion] = useState(0);
  const [apiKey, setApiKey] = useState("");
  const [showApiKeyPrompt, setShowApiKeyPrompt] = useState(false);
  const [apiKeyInput, setApiKeyInput] = useState("");
  const [selectedModel, setSelectedModel] = useState("");
  const [availableModels, setAvailableModels] = useState([]);
  const [defaultModel, setDefaultModel] = useState("claude-sonnet-4.5");
  const panelId = useId();
  const messagesContainerRef = useRef(null);
  const scrollAnchorRef = useRef(null);
  const textAreaRef = useRef(null);
  const activeJobRef = useRef(null);
  const hasLoadedHistoryRef = useRef(false);
  const resumePollRef = useRef(false);
  const POLL_DELAY_MS = 750;

  const videoKey = useMemo(
    () => normalizeVideoKey(videoId, extractVideoId(videoSrc)),
    [videoId, videoSrc]
  );
  const previousVideoKeyRef = useRef(videoKey);
  const endpoint = `/api/video-agent/${encodeURIComponent(videoKey)}`;
  const historyKey = useMemo(() => `videoChatHistory:${videoKey}`, [videoKey]);

  useEffect(() => {
    const storedApiKey = localStorage.getItem("videoAgentApiKey");
    if (storedApiKey) {
      setApiKey(storedApiKey);
    }
    const storedModel = localStorage.getItem("videoAgentModel");
    if (storedModel) {
      setSelectedModel(storedModel);
    }
  }, []);

  useEffect(() => {
    if (!apiKey) return;
    fetch("/api/video-agent/models", {
      headers: { "X-API-Key": apiKey },
    })
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (data?.models) {
          setAvailableModels(data.models);
          setDefaultModel(data.default || "claude-sonnet-4.5");
          if (!selectedModel) {
            setSelectedModel(data.default || "claude-sonnet-4.5");
          }
        }
      })
      .catch(() => {});
  }, [apiKey]);

  useEffect(() => {
    if (isOpen && textAreaRef.current) {
      textAreaRef.current.focus();
    }
  }, [isOpen]);

  const scrollToBottom = () => {
    const container = messagesContainerRef.current;
    if (container) {
      container.scrollTop = container.scrollHeight;
    } else if (scrollAnchorRef.current) {
      scrollAnchorRef.current.scrollIntoView({ behavior: "smooth" });
    }
  };

  useEffect(() => {
    if (!isOpen) return;
    requestAnimationFrame(scrollToBottom);
    const timeout = setTimeout(scrollToBottom, 0);
    return () => clearTimeout(timeout);
  }, [messages.length, isOpen]);

  const togglePanel = () => setIsOpen((prev) => !prev);

  const replaceInputValue = (nextValue, cursorPosition) => {
    setInputValue(nextValue);
    requestAnimationFrame(() => {
      if (textAreaRef.current) {
        textAreaRef.current.selectionStart = cursorPosition;
        textAreaRef.current.selectionEnd = cursorPosition;
      }
    });
  };

  const deletePreviousWord = (value, selectionStart, selectionEnd) => {
    if (selectionStart !== selectionEnd) {
      return {
        newValue: value.slice(0, selectionStart) + value.slice(selectionEnd),
        newCursor: selectionStart,
      };
    }

    let deleteStart = selectionStart;
    while (deleteStart > 0 && /\s/.test(value[deleteStart - 1])) {
      deleteStart -= 1;
    }
    while (deleteStart > 0 && !/\s/.test(value[deleteStart - 1])) {
      deleteStart -= 1;
    }

    return {
      newValue: value.slice(0, deleteStart) + value.slice(selectionEnd),
      newCursor: deleteStart,
    };
  };

  const handleInputKeyDown = (event) => {
    if (event.key === "Enter") {
      if (event.shiftKey) {
        return;
      }
      event.preventDefault();
      void sendMessage();
      return;
    }

    if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "w") {
      event.preventDefault();
      const target = event.currentTarget;
      if (!(target instanceof HTMLTextAreaElement)) {
        return;
      }
      const { newValue, newCursor } = deletePreviousWord(
        target.value,
        target.selectionStart,
        target.selectionEnd
      );
      replaceInputValue(newValue, newCursor);
    }
  };

  const saveApiKey = () => {
    const trimmedKey = apiKeyInput.trim();
    if (trimmedKey) {
      localStorage.setItem("videoAgentApiKey", trimmedKey);
      setApiKey(trimmedKey);
      setShowApiKeyPrompt(false);
      setApiKeyInput("");
    }
  };

  const handleApiKeySubmit = (event) => {
    event.preventDefault();
    saveApiKey();
  };

  const clearApiKey = () => {
    localStorage.removeItem("videoAgentApiKey");
    setApiKey("");
    setApiKeyInput("");
  };

  const delay = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

  const getAuthHeaders = () => (apiKey ? { "X-API-Key": apiKey } : {});

  const findLastAgentMessage = (items) =>
    [...items].reverse().find((message) => message.role === "agent");

  const sanitizeHistory = (raw) => {
    if (!Array.isArray(raw)) return [];
    return raw
      .filter((item) => item && typeof item === "object")
      .map((item) => ({
        id: String(item.id || `restored-${Date.now()}`),
        role: item.role === "user" ? "user" : "agent",
        content: typeof item.content === "string" ? item.content : "",
        createdAt: Number(item.createdAt) || Date.now(),
        streaming: Boolean(item.streaming),
        engineeredPrompt:
          typeof item.engineeredPrompt === "string" ? item.engineeredPrompt : undefined,
      }));
  };

  const loadLocalHistory = () => {
    try {
      const raw = localStorage.getItem(historyKey);
      if (!raw) return [];
      return sanitizeHistory(JSON.parse(raw));
    } catch (err) {
      console.warn("Failed to load local video chat history", err);
      return [];
    }
  };

  const persistHistory = (items) => {
    try {
      if (!items || items.length === 0) {
        localStorage.removeItem(historyKey);
        return;
      }
      localStorage.setItem(historyKey, JSON.stringify(items));
    } catch (err) {
      console.warn("Failed to persist video chat history", err);
    }
  };

  // Load persisted session/output from the video-agent so the UI can
  // restore messages after a page refresh or when reopening the panel.
  const loadPersistedSession = async () => {
    const localMessages = loadLocalHistory();
    const hasLocal = localMessages.length > 0;
    let workingMessages = localMessages;
    if (hasLocal) {
      setMessages(localMessages);
    }
    try {
      const url = endpoint;
      const res = await fetch(url, { method: "GET", headers: getAuthHeaders() });
      if (!res.ok) {
        hasLoadedHistoryRef.current = true;
        return;
      }
      const payload = await res.json();
      const restoredAt = Date.now();
      const msgs = [];
      if (payload?.prompt) {
        msgs.push({
          id: `user-restored-${restoredAt}`,
          role: "user",
          content: payload.prompt,
          createdAt: restoredAt,
          streaming: false,
          engineeredPrompt: payload.engineered_prompt,
        });
      }
      if (payload?.output) {
        msgs.push({
          id: `agent-restored-${restoredAt}`,
          role: "agent",
          content: payload.output,
          createdAt: restoredAt,
          streaming: !payload.finished,
        });
      }
      // Reflect session/cursor so polling can resume if desired
      if (payload?.session_id || typeof payload?.cursor === "number") {
        activeJobRef.current = {
          sessionKey: videoKey,
          cancelled: false,
          cursor: payload.cursor ?? 0,
        };
      }
      if (!hasLocal && msgs.length > 0) {
        setMessages(msgs);
        workingMessages = msgs;
      }
      if (!payload?.finished && !resumePollRef.current && apiKey) {
        let agentMessage = findLastAgentMessage(workingMessages);
        let agentMessageId = agentMessage?.id;
        if (!agentMessageId) {
          agentMessageId = `agent-restored-${Date.now()}`;
          const placeholder = {
            id: agentMessageId,
            role: "agent",
            content: payload?.output || "Loading video processing…",
            createdAt: Date.now(),
            streaming: true,
          };
          setMessages((prev) => [...prev, placeholder]);
          workingMessages = [...workingMessages, placeholder];
          agentMessage = placeholder;
        }
        resumePollRef.current = true;
        setIsStreaming(true);
        try {
          await pollVideoJob(
            { cursor: payload?.cursor ?? 0 },
            agentMessageId,
            agentMessage?.content || ""
          );
        } catch (err) {
          console.warn("Failed to resume video agent polling", err);
        } finally {
          setIsStreaming(false);
          activeJobRef.current = null;
        }
      }
    } catch (e) {
      console.warn("Failed to load persisted video session", e);
    } finally {
      hasLoadedHistoryRef.current = true;
    }
  };

  useEffect(() => {
    // Always attempt to load a persisted session when the component mounts
    // or when the video key / api key changes so history is available after refresh.
    void loadPersistedSession();
  }, [videoKey, apiKey]);

  const cancelActiveJob = () => {
    if (activeJobRef.current) {
      activeJobRef.current.cancelled = true;
    }
  };

  useEffect(() => {
    if (previousVideoKeyRef.current === videoKey) {
      return;
    }
    previousVideoKeyRef.current = videoKey;
    cancelActiveJob();
    hasLoadedHistoryRef.current = false;
    resumePollRef.current = false;
    setIsStreaming(false);
    setMessages([]);
    setError(null);
    setSessionVersion((prev) => prev + 1);
  }, [videoKey]);

  useEffect(() => {
    if (!hasLoadedHistoryRef.current) return;
    persistHistory(messages);
  }, [messages, historyKey]);

  const updateAgentMessage = (messageId, content, streaming) => {
    setMessages((prev) =>
      prev.map((message) =>
        message.id === messageId
          ? { ...message, content, streaming }
          : message
      )
    );
  };

  const attachEngineeredPrompt = (messageId, engineeredPrompt) => {
    if (!engineeredPrompt) return;
    setMessages((prev) =>
      prev.map((message) =>
        message.id === messageId
          ? { ...message, engineeredPrompt }
          : message
      )
    );
  };

  const startVideoJob = async (engineeredPrompt) => {
    const response = await fetch(endpoint, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        prompt: engineeredPrompt,
        videoSrc,
        resetSession: false,
        apiKey,
        model: selectedModel || undefined,
      }),
    });

    if (!response.ok) {
      const detail = await response.text().catch(() => "");
      throw new Error(detail || "Video agent request failed");
    }

    const payload = await response.json();
    // Use the videoKey (filename) as the canonical session identifier
    activeJobRef.current = { sessionKey: videoKey, cancelled: false };

    if (payload.error) {
      throw new Error(payload.error);
    }

    return payload;
  };

  const pollVideoJob = async (jobMeta, agentMessageId, initialBuffer = "") => {
    const sessionKey = videoKey; // always poll by filename/session key
    let cursor = typeof jobMeta?.cursor === "number" ? jobMeta.cursor : 0;
    let finished = false;
    let buffer = initialBuffer;

    while (!finished) {
      const activeJob = activeJobRef.current;
      if (!activeJob || activeJob.sessionKey !== sessionKey || activeJob.cancelled) {
        throw new Error("Video agent session cancelled");
      }

      // Poll by video identifier
      const params = new URLSearchParams();
      if (cursor > 0) {
        params.set("cursor", String(cursor));
      }

      const url = params.toString() ? `${endpoint}?${params.toString()}` : endpoint;
      const response = await fetch(url, {
        method: "GET",
        headers: getAuthHeaders(),
      });

      if (!response.ok) {
        const detail = await response.text().catch(() => "");
        throw new Error(detail || "Video agent poll failed");
      }

      const payload = await response.json();
      if (payload?.output) {
        buffer += payload.output;
        updateAgentMessage(agentMessageId, buffer, !payload.finished);
      }

      cursor = typeof payload?.cursor === "number" ? payload.cursor : cursor;

      if (payload?.error) {
        buffer += `\n⚠️ ${payload.error}\n`;
        finished = true;
        break;
      }

      finished = Boolean(payload?.finished);
      if (!finished) {
        await delay(POLL_DELAY_MS);
      }
    }

    return buffer;
  };

  const sendMessage = async () => {
    const trimmed = inputValue.trim();
    if (!trimmed || isStreaming) {
      return;
    }

    if (!apiKey) {
      setShowApiKeyPrompt(true);
      return;
    }

    setInputValue("");
    setError(null);

    const userMessageId = `user-${Date.now()}`;
    const userMessage = {
      id: userMessageId,
      role: "user",
      content: trimmed,
      createdAt: Date.now(),
    };

    const agentMessageId = `agent-${Date.now()}`;
    const agentPlaceholder = {
      id: agentMessageId,
      role: "agent",
      content: "",
      createdAt: Date.now(),
      streaming: true,
    };

    setMessages((prev) => [...prev, userMessage, agentPlaceholder]);
    setIsStreaming(true);

    // Show loading message immediately while the video job is being initialized/polled
    updateAgentMessage(agentMessageId, "Loading video processing…", true);

    let agentResponse = "";

    try {
      const jobMeta = await startVideoJob(trimmed);
      if (jobMeta?.engineered_prompt) {
        attachEngineeredPrompt(userMessageId, jobMeta.engineered_prompt);
      }
      agentResponse = await pollVideoJob(jobMeta, agentMessageId, "");
      updateAgentMessage(agentMessageId, agentResponse, false);
    } catch (err) {
      console.error("Video agent send error", err);
      const fallbackMessage = err instanceof Error ? err.message : "Unknown error";

      if (
        fallbackMessage.includes("401") ||
        fallbackMessage.includes("403") ||
        fallbackMessage.toLowerCase().includes("api key")
      ) {
        const warning = "⚠️ Authentication failed. Please check your API key.";
        updateAgentMessage(agentMessageId, warning, false);
        setError("Invalid API key");
        setShowApiKeyPrompt(true);
      } else {
        const warning = `⚠️ ${fallbackMessage}`;
        updateAgentMessage(agentMessageId, warning, false);
        setError(fallbackMessage);
      }
    } finally {
      setIsStreaming(false);
      activeJobRef.current = null;
    }
  };

  const resetChat = async () => {
    if (isStreaming) {
      cancelActiveJob();
      setIsStreaming(false);
    }

    setMessages([]);
    setError(null);
    setSessionVersion((prev) => prev + 1);
    localStorage.removeItem(historyKey);

    const headers = {};
    if (apiKey) {
      headers["X-API-Key"] = apiKey;
    }

    await fetch(`/api/video-agent/${encodeURIComponent(videoKey)}`, {
      method: "DELETE",
      headers,
    }).catch((err) => {
      console.warn("Failed to reset video chat session", err);
    });
  };

  const reloadVideo = () => {
    if (!videoDomId) {
      return;
    }

    const videoElement = document.getElementById(videoDomId);
    if (videoElement instanceof HTMLVideoElement) {
      const originalSrc =
        videoElement.getAttribute("data-original-src") || videoElement.currentSrc;
      const baseSrc = originalSrc.split("?")[0];
      const nextSrc = `${baseSrc}?cb=${Date.now()}`;
      videoElement.src = nextSrc;
      videoElement.load();
    }
  };

  return (
    <div className="video-chat-widget" data-session-version={sessionVersion}>
      <button type="button" className="video-chat-launcher" onClick={togglePanel}>
        💬 Chat about this video
      </button>

      {isOpen && (
        <section className="video-chat-panel" aria-labelledby={`${panelId}-title`}>
          <header className="video-chat-panel__header">
            <div>
              <h3 id={`${panelId}-title`}>Video Copilot Chat</h3>
              <p className="video-chat-panel__subtitle">
                {caption || videoSrc}
              </p>
            </div>
            <div style={{ display: "flex", gap: "0.5rem", alignItems: "center" }}>
              {apiKey && (
                <button
                  type="button"
                  className="video-chat-api-status"
                  onClick={() => setShowApiKeyPrompt(true)}
                  title="API Key configured"
                  style={{ fontSize: "0.9rem", padding: "0.25rem 0.5rem" }}
                >
                  🔑
                </button>
              )}
              <button
                type="button"
                className="video-chat-close"
                onClick={togglePanel}
                aria-label="Close chat panel"
              >
                <span aria-hidden="true">✕</span>
                <span className="video-chat-close__label">Close</span>
              </button>
            </div>
          </header>

          <div className="video-chat-messages" ref={messagesContainerRef}>
            {messages.length === 0 && (
              <div className="video-chat-empty">
                Ask Copilot about this render. Context stays scoped to the video
                until you reset the conversation.
              </div>
            )}

            {messages.map((message) => (
              (() => {
                const { text, toolCalls } = parseToolCalls(message.content);
                return (
                  <article
                    key={message.id}
                    className={`video-chat-bubble video-chat-bubble--${message.role}`}
                  >
                    <div className="video-chat-bubble__content">
                      {text || (message.streaming ? "…" : null)}
                      {message.role === "user" && message.engineeredPrompt && (
                        <details className="video-chat-engineered">
                          <summary>Prompt engineering context</summary>
                          <pre>{message.engineeredPrompt}</pre>
                        </details>
                      )}
                      {message.role === "agent" &&
                        toolCalls.map((toolCall, index) => (
                          <details
                            key={`${message.id}-tool-${index}`}
                            className="video-chat-toolcall"
                          >
                            <summary>
                              Tool: {toolCall.tool || "unknown"} ·{" "}
                              {toolCall.phase || "event"}
                              {toolCall.summary ? ` — ${toolCall.summary}` : ""}
                            </summary>
                            {toolCall.details && (
                              <pre>{JSON.stringify(toolCall.details, null, 2)}</pre>
                            )}
                          </details>
                        ))}
                    </div>
                    <footer className="video-chat-bubble__meta">
                      <span>{message.role === "user" ? "You" : "Agent"}</span>
                      <span>{formatTime(message.createdAt)}</span>
                    </footer>
                  </article>
                );
              })()
            ))}
            <div ref={scrollAnchorRef} />
          </div>

          {error && <p className="video-chat-error">⚠️ {error}</p>}

          {showApiKeyPrompt && (
            <div className="video-chat-api-prompt" style={{
              padding: "1rem",
              background: "#2a2a2a",
              borderRadius: "0.5rem",
              marginBottom: "1rem"
            }}>
              <h4 style={{ marginTop: 0 }}>API Key Required</h4>
              <p style={{ fontSize: "0.9rem", color: "#aaa" }}>
                Enter your API key to use the video agent. It will be stored locally in your browser.
              </p>
              <form onSubmit={handleApiKeySubmit}>
                <input
                  type="password"
                  value={apiKeyInput}
                  onChange={(e) => setApiKeyInput(e.target.value)}
                  placeholder="Enter API key"
                  style={{
                    width: "100%",
                    padding: "0.5rem",
                    marginBottom: "0.5rem",
                    borderRadius: "0.25rem",
                    border: "1px solid #555",
                    background: "#1a1a1a",
                    color: "#fff"
                  }}
                />
                <div style={{ display: "flex", gap: "0.5rem" }}>
                  <button
                    type="submit"
                    style={{ flex: 1 }}
                  >
                    Save API Key
                  </button>
                  {apiKey && (
                    <button
                      type="button"
                      onClick={clearApiKey}
                      style={{ flex: 1, background: "#d9534f" }}
                    >
                      Clear Saved Key
                    </button>
                  )}
                  <button
                    type="button"
                    onClick={() => setShowApiKeyPrompt(false)}
                    style={{ background: "#555" }}
                  >
                    Cancel
                  </button>
                </div>
              </form>
            </div>
          )}

          <div className="video-chat-input">
            <textarea
              ref={textAreaRef}
              value={inputValue}
              placeholder="Share feedback, ask for revisions, or request timestamps"
              onChange={(event) => setInputValue(event.target.value)}
              onKeyDown={handleInputKeyDown}
              rows={3}
              disabled={isStreaming}
            />
            {apiKey && availableModels.length > 0 && (
              <div className="video-chat-model-row">
                <label className="video-chat-model-label" htmlFor={`${panelId}-model`}>
                  Model
                </label>
                <select
                  id={`${panelId}-model`}
                  className="video-chat-model-select"
                  value={selectedModel || defaultModel}
                  onChange={(e) => {
                    setSelectedModel(e.target.value);
                    localStorage.setItem("videoAgentModel", e.target.value);
                  }}
                  disabled={isStreaming}
                  title="Select AI model"
                >
                  {["fast", "standard", "premium"].map((tier) => {
                    const tierModels = availableModels.filter((m) => m.tier === tier);
                    if (tierModels.length === 0) return null;
                    return (
                      <optgroup key={tier} label={tier.charAt(0).toUpperCase() + tier.slice(1)}>
                        {tierModels.map((m) => (
                          <option key={m.id} value={m.id}>
                            {m.label}{m.id === defaultModel ? " (default)" : ""}
                          </option>
                        ))}
                      </optgroup>
                    );
                  })}
                </select>
              </div>
            )}
            <div className="video-chat-actions">
              <button
                type="button"
                onClick={sendMessage}
                disabled={isStreaming || inputValue.trim().length === 0}
              >
                {isStreaming ? "Streaming…" : "Send"}
              </button>
              <button type="button" onClick={resetChat} disabled={isStreaming}>
                Reset Chat
              </button>
              <button type="button" onClick={reloadVideo}>
                Reload Video
              </button>
            </div>
          </div>
        </section>
      )}
    </div>
  );
}

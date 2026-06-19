import { randomUUID } from "node:crypto";

export interface VideoAgentMessageOptions {
  videoId: string;
  videoSrc: string;
  prompt: string;
  resetSession?: boolean;
  apiKey?: string;
  model?: string;
}

export interface VideoAgentResponse {
  sessionId: string;
  stream: ReadableStream<Uint8Array>;
}

interface VideoSessionMeta {
  sessionId: string;
  videoId: string;
  videoSrc: string;
  createdAt: number;
}

export interface StartJobResponse {
  video_id: string;
  cursor: number;
  finished: boolean;
  error?: string | null;
}

export interface PollJobResponse extends StartJobResponse {
  output: string;
}

export interface PollJobParams {
  videoId: string;
  cursor?: number;
  apiKey?: string;
}

const SESSION_STORE = new Map<string, VideoSessionMeta>();

const DEFAULT_TIMEOUT_MS = 120_000;
const DEFAULT_AGENT_URL = "http://127.0.0.1:9915";
const POLL_INTERVAL_MS = 500;

interface MockJob {
  output: string;
  videoId: string;
}

const MOCK_JOBS = new Map<string, MockJob>();

function normalizeKey(value: string): string {
  return value.trim().toLowerCase();
}

function resolveEnv(key: string): string | undefined {
  if (typeof import.meta !== "undefined" && import.meta.env) {
    const envValue = (import.meta as unknown as { env: Record<string, string | undefined> })
      .env?.[key];
    if (envValue) {
      return envValue;
    }
  }
  return typeof process !== "undefined" ? process.env?.[key] : undefined;
}

export class VideoAgentClient {
  private baseUrl?: string;

  private timeoutMs: number;

  constructor() {
    this.baseUrl = resolveEnv("COPILOT_AGENT_URL") ?? DEFAULT_AGENT_URL;
    const timeoutOverride = resolveEnv("COPILOT_AGENT_TIMEOUT_MS");
    const parsedTimeout = timeoutOverride ? Number(timeoutOverride) : undefined;
    this.timeoutMs = Number.isFinite(parsedTimeout)
      ? Number(parsedTimeout)
      : DEFAULT_TIMEOUT_MS;
  }

  async sendMessage(
    options: VideoAgentMessageOptions
  ): Promise<VideoAgentResponse> {
    const job = await this.startJob(options);
    const stream = this.createPollingStream({
      videoId: options.videoId,
      apiKey: options.apiKey,
    });

    return {
      // Use the videoId as the canonical session identifier when session_id is absent
      sessionId: job.session_id || options.videoId,
      stream,
    };
  }

  async startJob(
    options: VideoAgentMessageOptions
  ): Promise<StartJobResponse> {
    const { videoId, videoSrc, resetSession = false } = options;

    if (!this.baseUrl) {
      this.ensureLocalSession(videoId, videoSrc, resetSession);
      return this.startMockJob(options);
    }

    return this.startRemoteJob(options);
  }

  async pollJob(params: PollJobParams): Promise<PollJobResponse> {
    if (!this.baseUrl) {
      return this.pollMockJob(params);
    }
    return this.pollRemoteJob(params);
  }

  async getModels(apiKey?: string): Promise<{ models: Array<{ id: string; label: string; tier: string }>; default: string }> {
    if (!this.baseUrl) {
      return { models: [], default: "gpt-5-mini" };
    }

    const headers: Record<string, string> = {};
    if (apiKey) {
      headers["X-API-Key"] = apiKey;
    }

    const response = await this.fetchWithTimeout(
      `${this.baseUrl}/api/video-agent/models`,
      { method: "GET", headers }
    );

    if (!response.ok) {
      throw new Error(`Failed to fetch models (${response.status})`);
    }

    return (await response.json()) as { models: Array<{ id: string; label: string; tier: string }>; default: string };
  }

  async resetSession(videoId: string, apiKey?: string): Promise<void> {
    const normalizedKey = normalizeKey(videoId);
    SESSION_STORE.delete(normalizedKey);

    if (!this.baseUrl) {
      return;
    }

    try {
      const headers: Record<string, string> = {};
      if (apiKey) {
        headers["X-API-Key"] = apiKey;
      }
      await fetch(`${this.baseUrl}/api/video-agent/${encodeURIComponent(videoId)}`, {
        method: "DELETE",
        headers,
      });
    } catch (error) {
      console.warn("Failed to reset remote video agent session", error);
    }
  }

  private createSession(videoId: string, videoSrc: string): VideoSessionMeta {
    return {
      sessionId: randomUUID(),
      videoId,
      videoSrc,
      createdAt: Date.now(),
    };
  }

  private ensureLocalSession(
    videoId: string,
    videoSrc: string,
    resetSession: boolean
  ): VideoSessionMeta {
    const normalizedKey = normalizeKey(videoId || videoSrc);
    let session = SESSION_STORE.get(normalizedKey);

    if (!session || resetSession) {
      session = this.createSession(videoId, videoSrc);
      SESSION_STORE.set(normalizedKey, session);
    }

    return session;
  }

  private startMockJob({
    prompt,
    videoId,
    videoSrc,
  }: VideoAgentMessageOptions): StartJobResponse {
    const placeholder =
      `⚠️ Copilot agent server is not configured (set COPILOT_AGENT_URL).\n` +
      `Here is a placeholder response for ${videoSrc} based on your prompt:\n\n${prompt}\n`;

    // Store mock job under the video id only; polling is done by videoId (filename)
    MOCK_JOBS.set(videoId, { output: placeholder, videoId });

    return {
      video_id: videoId,
      cursor: 0,
      finished: false,
      error: null,
    };
  }

  private pollMockJob({
    videoId,
    cursor = 0,
  }: PollJobParams): PollJobResponse {
    const job = MOCK_JOBS.get(videoId);
    if (!job) {
      throw new Error("Mock job not found");
    }

    const output = job.output.slice(cursor);
    const nextCursor = job.output.length;

    return {
      video_id: job.videoId,
      output,
      cursor: nextCursor,
      finished: true,
      error: null,
    };
  }

  private async startRemoteJob({
    prompt,
    videoId,
    videoSrc,
    resetSession,
    apiKey,
    model,
  }: VideoAgentMessageOptions): Promise<StartJobResponse> {
    if (!this.baseUrl) {
      throw new Error("Missing COPILOT_AGENT_URL environment variable");
    }

    const headers: Record<string, string> = {
      "Content-Type": "application/json",
    };

    if (apiKey) {
      headers["X-API-Key"] = apiKey;
    }

    const response = await this.fetchWithTimeout(
      `${this.baseUrl}/api/video-agent/${encodeURIComponent(videoId)}`,
      {
        method: "POST",
        headers,
        body: JSON.stringify({
          prompt,
          video_src: videoSrc,
          resetSession,
          api_key: apiKey,
          model: model || undefined,
        }),
      }
    );

    if (!response.ok) {
      const detail = await response.text().catch(() => "");
      throw new Error(detail || `Video agent server error (${response.status})`);
    }

    return (await response.json()) as StartJobResponse;
  }

  private createPollingStream({
    videoId,
    apiKey,
  }: {
    videoId: string;
    apiKey?: string;
  }): ReadableStream<Uint8Array> {
    const encoder = new TextEncoder();
    let cancelled = false;

    return new ReadableStream<Uint8Array>({
      start: async (controller) => {
        let cursor = 0;
        let finished = false;

        try {
          while (!cancelled && !finished) {
            const status = await this.pollJob({
              videoId,
              // jobId intentionally omitted; polling uses videoId only
              cursor,
              apiKey,
            });

            if (status.output) {
              controller.enqueue(encoder.encode(status.output));
            }

            cursor = status.cursor ?? cursor;
            finished = status.finished;

            if (status.error) {
              controller.enqueue(
                encoder.encode(`\n⚠️ ${status.error}\n`)
              );
              finished = true;
            }

            if (!finished) {
              await this.delay(POLL_INTERVAL_MS);
            }
          }
        } catch (error) {
          const message =
            error instanceof Error ? error.message : String(error);
          controller.enqueue(encoder.encode(`\n⚠️ ${message}\n`));
        } finally {
          controller.close();
        }
      },
      cancel: () => {
        cancelled = true;
      },
    });
  }

  private async pollRemoteJob({
    videoId,
    cursor = 0,
    apiKey,
  }: PollJobParams): Promise<PollJobResponse> {
    if (!this.baseUrl) {
      throw new Error("Missing COPILOT_AGENT_URL environment variable");
    }

    const url = new URL(
      `${this.baseUrl}/api/video-agent/${encodeURIComponent(videoId)}`
    );
    // Polling is by videoId (filename).
    if (cursor > 0) {
      url.searchParams.set("cursor", String(cursor));
    }

    const headers: Record<string, string> = {};
    if (apiKey) {
      headers["X-API-Key"] = apiKey;
    }

    const response = await this.fetchWithTimeout(url.toString(), {
      method: "GET",
      headers,
    });

    if (!response.ok) {
      const detail = await response.text().catch(() => "");
      throw new Error(detail || `Video agent poll failed (${response.status})`);
    }

    return (await response.json()) as PollJobResponse;
  }

  private async fetchWithTimeout(
    url: string,
    init?: RequestInit
  ): Promise<Response> {
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), this.timeoutMs);

    try {
      return await fetch(url, { ...init, signal: controller.signal });
    } finally {
      clearTimeout(timeout);
    }
  }

  private delay(ms: number): Promise<void> {
    return new Promise((resolve) => setTimeout(resolve, ms));
  }
}

let client: VideoAgentClient | null = null;

export function getVideoAgentClient(): VideoAgentClient {
  if (!client) {
    client = new VideoAgentClient();
  }
  return client;
}

import type { APIRoute } from "astro";
import { getVideoAgentClient } from "../../../lib/videoAgentClient";

export const prerender = false;

const JSON_HEADERS = { "Content-Type": "application/json" } as const;

const VIDEO_AGENT_SYSTEM_PROMPT = `
You are the Music Course video engineering agent responsible for keeping declarative video specs, legacy Manim scenes, and rendered media in sync.

Rules you must follow on every request:
1. If you change any spec, Manim scene, helper module, or parameter that affects visuals or audio, you must immediately re-render the video. Use the canonical command (adjust the spec filename as needed):

   cd /path/to/music-course/anim
   python -m video_dsl.cli specs/<spec_file>.py --render --media-dir ../public/anim --use-wrapper -q l --disable-caching

   Report the exact command you ran, note any errors, and confirm the output path in /public/anim/videos.
2. If no files changed, explicitly state "No render needed" and explain why.
3. Never claim a render is refreshed unless you actually executed the render command or verified a new file timestamp.
4. After rendering, remind the user to refresh/reload the affected video player.
5. Consult .github/instructions/animation-creation.instructions.md and .github/instructions/animation-specs.instructions.md before modifying specs.

When you cannot re-render (missing spec, bad command, etc.), ask for the needed details instead of fabricating results.
`.trim();

function buildEngineeredPrompt({
  userPrompt,
  videoId,
  videoSrc,
}: {
  userPrompt: string;
  videoId: string;
  videoSrc: string;
}): string {
  const contextLines = [
    `Video ID: ${videoId || "unknown"}`,
    `Video source: ${videoSrc || "unknown"}`,
  ].join("\n");

  return `${VIDEO_AGENT_SYSTEM_PROMPT}

Video context:
${contextLines}

User prompt:
${userPrompt}`.trim();
}

function errorResponse(message: string, status = 400) {
  return new Response(JSON.stringify({ error: message }), {
    status,
    headers: JSON_HEADERS,
  });
}

export const POST: APIRoute = async ({ params, request }) => {
  const videoParam = params.videoId ? decodeURIComponent(params.videoId) : "";

  if (!videoParam) {
    return errorResponse("Missing video identifier", 400);
  }

  let body: Record<string, unknown>;

  try {
    body = await request.json();
  } catch (error) {
    return errorResponse("Invalid JSON body", 400);
  }

  const prompt = String(body?.prompt ?? "").trim();
  const videoSrc = String(body?.videoSrc ?? videoParam).trim();
  const resetSession = Boolean(body?.resetSession);
  const apiKey = String(body?.apiKey ?? "").trim();
  const model = body?.model ? String(body.model).trim() : undefined;

  if (!prompt) {
    return errorResponse("Prompt is required", 400);
  }

  try {
    const engineeredPrompt = buildEngineeredPrompt({
      userPrompt: prompt,
      videoId: videoParam,
      videoSrc,
    });

    const client = getVideoAgentClient();
    const job = await client.startJob({
      prompt: engineeredPrompt,
      videoId: videoParam,
      videoSrc,
      resetSession,
      apiKey,
      model,
    });

    return new Response(JSON.stringify(job), {
      status: 200,
      headers: JSON_HEADERS,
    });
  } catch (error) {
    console.error("Video agent error", error);
    return errorResponse("Video agent server unavailable", 502);
  }
};

export const GET: APIRoute = async ({ params, request }) => {
  const videoParam = params.videoId ? decodeURIComponent(params.videoId) : "";

  if (!videoParam) {
    return errorResponse("Missing video identifier", 400);
  }

  const url = new URL(request.url);
  const cursorParam = url.searchParams.get("cursor");
  const cursor = cursorParam ? Number(cursorParam) : 0;
  const apiKey = request.headers.get("x-api-key") || "";

  try {
    const client = getVideoAgentClient();
    const status = await client.pollJob({
      videoId: videoParam,
      cursor: Number.isFinite(cursor) ? cursor : 0,
      apiKey,
    });

    return new Response(JSON.stringify(status), {
      status: 200,
      headers: JSON_HEADERS,
    });
  } catch (error) {
    console.error("Video agent poll error", error);
    return errorResponse("Video agent server unavailable", 502);
  }
};

export const DELETE: APIRoute = async ({ params, request }) => {
  const videoParam = params.videoId ? decodeURIComponent(params.videoId) : "";

  if (!videoParam) {
    return errorResponse("Missing video identifier", 400);
  }

  const apiKey = request.headers.get("x-api-key") || "";

  const client = getVideoAgentClient();
  await client.resetSession(videoParam, apiKey);

  return new Response(null, {
    status: 204,
    headers: {
      "Cache-Control": "no-store",
    },
  });
};

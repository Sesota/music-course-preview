import type { APIRoute } from "astro";
import { getVideoAgentClient } from "../../../lib/videoAgentClient";

export const prerender = false;

export const GET: APIRoute = async ({ request }) => {
  const apiKey = request.headers.get("x-api-key") || "";

  try {
    const client = getVideoAgentClient();
    const models = await client.getModels(apiKey);
    return new Response(JSON.stringify(models), {
      status: 200,
      headers: { "Content-Type": "application/json" },
    });
  } catch (error) {
    return new Response(JSON.stringify({ error: "Failed to fetch models" }), {
      status: 502,
      headers: { "Content-Type": "application/json" },
    });
  }
};

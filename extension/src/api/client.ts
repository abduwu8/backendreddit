import { API_BASE_URL } from "../utils/constants";
import type { RedditThread, ThreadSummary } from "../types/reddit";

const API_URL_CANDIDATES = [
  API_BASE_URL,
  "http://127.0.0.1:8000",
  "http://localhost:8000",
].filter((url, index, arr) => arr.indexOf(url) === index);

class ApiError extends Error {
  constructor(
    message: string,
    readonly status?: number,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

async function parseError(response: Response): Promise<string> {
  try {
    const body = (await response.json()) as { detail?: string | unknown; message?: string };
    if (typeof body.detail === "string") return body.detail;
    if (typeof body.message === "string") return body.message;
    return `Request failed (${response.status})`;
  } catch {
    return `Request failed (${response.status})`;
  }
}

async function fetchWithFallback(
  path: string,
  init?: RequestInit,
): Promise<Response> {
  let lastError: unknown;

  for (const baseUrl of API_URL_CANDIDATES) {
    try {
      const response = await fetch(`${baseUrl}${path}`, init);
      return response;
    } catch (err) {
      lastError = err;
    }
  }

  throw lastError ?? new Error("Network error");
}

async function postJson<T>(path: string, payload: unknown): Promise<T> {
  let response: Response;
  try {
    response = await fetchWithFallback(path, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
  } catch {
    throw new ApiError(
      "Cannot reach the backend. Start it with: docker compose up --build " +
        `(expected at ${API_BASE_URL})`,
    );
  }

  if (!response.ok) {
    throw new ApiError(await parseError(response), response.status);
  }

  return (await response.json()) as T;
}

interface AnalyzeApiResponse {
  threadId: string;
  summary: string;
  keyPoints: string[];
  discussionSummary: string;
  consensus: string;
  disagreements: string[];
  bestComments: Array<{
    comment: {
      id: string;
      author: string;
      body: string;
      score: number;
      parentId?: string | null;
      depth?: number;
    };
    reason: string;
  }>;
  cached?: boolean;
}

function mapAnalyzeResponse(data: AnalyzeApiResponse): ThreadSummary {
  return {
    summary: data.summary,
    keyPoints: data.keyPoints,
    discussionSummary: data.discussionSummary,
    consensus: data.consensus,
    disagreements: data.disagreements ?? [],
    bestComments: data.bestComments.map((item) => ({
      comment: {
        id: item.comment.id,
        author: item.comment.author,
        body: item.comment.body,
        score: item.comment.score,
        parentId: item.comment.parentId ?? null,
        depth: item.comment.depth ?? 0,
        createdAt: "",
      },
      reason: item.reason,
    })),
    cached: data.cached,
  };
}

/** Analyze thread: indexes comments, generates AI summary (with server-side caching). */
export async function summarizeThread(thread: RedditThread): Promise<ThreadSummary> {
  const data = await postJson<AnalyzeApiResponse>("/api/v1/threads/analyze", {
    thread,
  });
  return mapAnalyzeResponse(data);
}

/** Health check against FastAPI backend. */
export async function pingBackend(): Promise<boolean> {
  try {
    const response = await fetchWithFallback("/health");
    return response.ok;
  } catch {
    return false;
  }
}

export { ApiError };

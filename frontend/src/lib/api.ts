// Typed API client — thin fetch wrapper against the Django backend, using JWT auth.
// On a 401 (expired access token), automatically attempts one token refresh and
// retries the request once before giving up — transparent to callers.
import type {
  TestRunListItem,
  TestRunSummary,
  TestRunDetail,
  NLQueryResponse,
} from "./types";
import { getAccessToken, refreshAccessToken } from "./auth";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

async function apiFetch<T>(path: string, init?: RequestInit, _retried = false): Promise<T> {
  const token = getAccessToken();
  const headers: Record<string, string> = { "Content-Type": "application/json" };
  if (token) headers["Authorization"] = `Bearer ${token}`;

  const res = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: { ...headers, ...(init?.headers ?? {}) },
  });

  if (res.status === 401 && !_retried) {
    const refreshed = await refreshAccessToken();
    if (refreshed) {
      return apiFetch<T>(path, init, true);
    }
  }

  if (!res.ok) {
    throw new Error(`API error ${res.status}: ${await res.text()}`);
  }
  return res.json() as Promise<T>;
}

export function getTestRunSummary(): Promise<TestRunSummary> {
  return apiFetch<TestRunSummary>("/testruns/runs/summary/");
}

export function getTestRuns(): Promise<{ results: TestRunListItem[]; count: number }> {
  return apiFetch("/testruns/runs/");
}

export function getTestRunDetail(id: string): Promise<TestRunDetail> {
  return apiFetch<TestRunDetail>(`/testruns/runs/${id}/`);
}

export function postNaturalLanguageQuery(query: string): Promise<NLQueryResponse> {
  return apiFetch<NLQueryResponse>("/orchestration/query/", {
    method: "POST",
    body: JSON.stringify({ query }),
  });
}

export { apiFetch };

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api";

async function fetchJson<T>(path: string): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`);
  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }
  return response.json() as Promise<T>;
}

export const apiClient = {
  getDashboard: () => fetchJson("/dashboard/summary"),
  getBriefing: () => fetchJson("/briefing/latest"),
  askQuestion: (question: string) => fetchJson(`/ask?${new URLSearchParams({ question }).toString()}`),
};

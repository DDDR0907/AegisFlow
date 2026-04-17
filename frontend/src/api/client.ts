import type { Finding, Scan, Target } from "../types";

const apiBase = "";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${apiBase}${path}`, {
    headers: { "Content-Type": "application/json", ...(init?.headers || {}) },
    ...init,
  });
  if (!response.ok) {
    const detail = await response.text();
    throw new Error(detail || `Request failed: ${response.status}`);
  }
  if (response.status === 204) {
    return undefined as T;
  }
  return response.json() as Promise<T>;
}

export const api = {
  listTargets: () => request<Target[]>("/api/targets"),
  createTarget: (payload: Partial<Target>) =>
    request<Target>("/api/targets", { method: "POST", body: JSON.stringify(payload) }),
  createSession: (targetId: number, payload: Record<string, unknown>) =>
    request(`/api/targets/${targetId}/credentials/session`, { method: "POST", body: JSON.stringify(payload) }),
  createScan: (payload: Record<string, unknown>) =>
    request<Scan>("/api/scans", { method: "POST", body: JSON.stringify(payload) }),
  getScan: (scanId: string | number) => request<Scan & { findings: Finding[] }>(`/api/scans/${scanId}`),
  getFindings: (scanId: string | number) => request<Finding[]>(`/api/scans/${scanId}/findings`),
  getFinding: (findingId: string | number) => request<Finding>(`/api/findings/${findingId}`),
  updateFalsePositive: (findingId: string | number, false_positive: boolean) =>
    request<Finding>(`/api/findings/${findingId}/false-positive`, {
      method: "POST",
      body: JSON.stringify({ false_positive }),
    }),
};

export type Recommendation = "bid" | "review" | "skip";
export type Risk = "low" | "medium" | "high";
export type ProposalStatus = "drafted" | "approved";

export interface Job {
  id: string;
  title: string;
  description: string;
  skills: string[];
  budget_min: number;
  budget_max: number;
  connects: number;
  client_name: string;
  risk: Risk;
  fit_score: number;
  recommendation: Recommendation;
  created_at: string;
}

export interface Proposal {
  id: string;
  job_id: string;
  job_title: string;
  cover_letter: string;
  proposed_rate: number | null;
  status: ProposalStatus;
  idempotency_key: string;
  created_at: string;
  updated_at: string;
}

export interface ProposalInput {
  job_id: string;
  cover_letter: string;
  proposed_rate: number | null;
  idempotency_key: string;
}

export interface Health {
  status: "ok";
  adapter: string;
  mode: string;
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(path, {
    ...init,
    headers: {
      ...(init?.body ? { "Content-Type": "application/json" } : {}),
      ...init?.headers,
    },
  });
  if (!response.ok) {
    const body = await response.json().catch(() => null);
    throw new Error(body?.detail ?? `Request failed (${response.status})`);
  }
  return response.json() as Promise<T>;
}

export const api = {
  health: () => request<Health>("/api/health"),
  jobs: (query = "", recommendation = "") => {
    const params = new URLSearchParams();
    if (query.trim()) params.set("query", query.trim());
    if (recommendation) params.set("recommendation", recommendation);
    const suffix = params.size ? `?${params.toString()}` : "";
    return request<Job[]>(`/api/jobs${suffix}`);
  },
  draftTemplate: (jobId: string) =>
    request<ProposalInput>(`/api/jobs/${encodeURIComponent(jobId)}/draft`, {
      method: "POST",
    }),
  proposals: () => request<Proposal[]>("/api/proposals"),
  saveProposal: (payload: ProposalInput) =>
    request<Proposal>("/api/proposals", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  approveProposal: (id: string) =>
    request<Proposal>(`/api/proposals/${encodeURIComponent(id)}/approve`, {
      method: "POST",
    }),
};

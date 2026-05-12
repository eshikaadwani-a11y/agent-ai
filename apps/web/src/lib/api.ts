import type {
  AgentRun,
  AnalyticsSummary,
  GeneratedFile,
  Project,
  ProjectKind,
} from "./types";

export const API_BASE =
  process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
const V1 = `${API_BASE}/api/v1`;

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${V1}${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...(init?.headers ?? {}) },
    cache: "no-store",
  });
  if (!res.ok) {
    const detail = await res.text().catch(() => res.statusText);
    throw new Error(`API ${res.status}: ${detail}`);
  }
  if (res.status === 204) return undefined as T;
  return res.json() as Promise<T>;
}

export interface DeploymentPlan {
  summary: string;
  frontend_target: string;
  backend_target: string;
  steps: string[];
  artifacts: { filename: string; description: string; content: string; language: string }[];
  env_vars: { key: string; description: string; required: boolean; example?: string }[];
}

export interface RefactorResult {
  refactored_code: string;
  explanation: string;
  changes: { title: string; rationale: string }[];
  migration_plan: string[];
}

export interface RepositoryAnalysis {
  summary: string;
  languages: Record<string, number>;
  architecture: string;
  documentation: string;
  improvements: { area: string; suggestion: string; impact: string }[];
  security_issues: { severity: string; title: string; file?: string; recommendation: string }[];
}

export const api = {
  listProjects: () => request<Project[]>("/projects"),
  getProject: (id: string) => request<Project>(`/projects/${id}`),
  createProject: (body: { prompt: string; name?: string; kind?: ProjectKind; auto_start?: boolean }) =>
    request<Project>("/projects", { method: "POST", body: JSON.stringify(body) }),
  startProject: (id: string) =>
    request<Project>(`/projects/${id}/start`, { method: "POST" }),
  deleteProject: (id: string) =>
    request<void>(`/projects/${id}`, { method: "DELETE" }),

  getTimeline: (id: string) => request<AgentRun[]>(`/projects/${id}/agents`),
  listFiles: (id: string) => request<GeneratedFile[]>(`/projects/${id}/files`),

  analytics: () => request<AnalyticsSummary>("/analytics/summary"),
  deploymentPlan: (id?: string) =>
    request<DeploymentPlan>(id ? `/deployment/plan/${id}` : "/deployment/plan"),

  refactor: (body: { code: string; language?: string; instruction?: string }) =>
    request<RefactorResult>("/refactor", { method: "POST", body: JSON.stringify(body) }),

  addRepository: (body: { url: string; default_branch?: string }) =>
    request<{ id: string }>("/repositories", { method: "POST", body: JSON.stringify(body) }),
  analyzeRepository: (id: string) =>
    request<RepositoryAnalysis>(`/repositories/${id}/analyze`, { method: "POST" }),

  remember: (body: { content: string; scope?: string }) =>
    request("/memory/remember", { method: "POST", body: JSON.stringify(body) }),
  recall: (body: { query: string; top_k?: number }) =>
    request<{ id: string; content: string; scope: string; score: number }[]>("/memory/recall", {
      method: "POST",
      body: JSON.stringify(body),
    }),
};

export function projectSocketUrl(projectId: string): string {
  const base = API_BASE.replace(/^http/, "ws");
  return `${base}/api/v1/ws/projects/${projectId}`;
}

/**
 * Shared contracts between the ForgeOS web app and API.
 * Keep this file in sync with `apps/api/app/schemas`.
 */

export type AgentRole =
  | "product_manager"
  | "architect"
  | "designer"
  | "backend"
  | "frontend"
  | "qa";

export const AGENT_ORDER: AgentRole[] = [
  "product_manager",
  "architect",
  "designer",
  "backend",
  "frontend",
  "qa",
];

export type AgentStatus =
  | "pending"
  | "running"
  | "completed"
  | "failed"
  | "skipped";

export type ProjectStatus =
  | "draft"
  | "planning"
  | "generating"
  | "completed"
  | "failed"
  | "archived";

export type ProjectKind =
  | "saas"
  | "ecommerce"
  | "social"
  | "learning"
  | "ai_tool"
  | "dashboard"
  | "crm"
  | "other";

export interface Artifact {
  id: string;
  agent: AgentRole;
  kind: string;
  title: string;
  content: string;
  language?: string;
  createdAt: string;
}

export interface GeneratedFile {
  id: string;
  path: string;
  content: string;
  language: string;
  agent: AgentRole;
  bytes: number;
  createdAt: string;
}

export interface AgentRun {
  id: string;
  role: AgentRole;
  status: AgentStatus;
  progress: number;
  startedAt?: string;
  completedAt?: string;
  logs: AgentLog[];
  artifacts: Artifact[];
}

export interface AgentLog {
  ts: string;
  level: "info" | "warn" | "error" | "debug";
  message: string;
}

export interface Project {
  id: string;
  name: string;
  prompt: string;
  kind: ProjectKind;
  status: ProjectStatus;
  progress: number;
  createdAt: string;
  updatedAt: string;
  agents: AgentRun[];
  fileCount: number;
}

export interface AnalyticsSummary {
  projectsGenerated: number;
  filesGenerated: number;
  linesOfCode: number;
  bugsFixed: number;
  avgGenerationSeconds: number;
  agentPerformance: { role: AgentRole; successRate: number; avgSeconds: number }[];
}

/** WebSocket event envelope streamed from the orchestrator. */
export type WsEvent =
  | { type: "project.status"; projectId: string; status: ProjectStatus; progress: number }
  | { type: "agent.status"; projectId: string; role: AgentRole; status: AgentStatus; progress: number }
  | { type: "agent.log"; projectId: string; role: AgentRole; log: AgentLog }
  | { type: "agent.artifact"; projectId: string; role: AgentRole; artifact: Artifact }
  | { type: "file.created"; projectId: string; file: GeneratedFile };

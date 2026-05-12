export type AgentRole =
  | "product_manager"
  | "architect"
  | "designer"
  | "backend"
  | "frontend"
  | "qa";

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
  kind: string;
  title: string;
  content: string;
  language?: string | null;
  created_at: string;
}

export interface AgentLog {
  id: string;
  level: string;
  message: string;
  created_at: string;
}

export interface AgentRun {
  id: string;
  role: AgentRole;
  order_index: number;
  status: AgentStatus;
  progress: number;
  started_at?: string | null;
  completed_at?: string | null;
  logs: AgentLog[];
  artifacts: Artifact[];
}

export interface GeneratedFile {
  id: string;
  path: string;
  content: string;
  language: string;
  agent: AgentRole;
  bytes: number;
  created_at: string;
}

export interface Project {
  id: string;
  name: string;
  prompt: string;
  kind: ProjectKind;
  status: ProjectStatus;
  progress: number;
  created_at: string;
  updated_at: string;
  agents?: AgentRun[];
  files?: GeneratedFile[];
}

export interface AnalyticsSummary {
  projects_generated: number;
  files_generated: number;
  lines_of_code: number;
  bugs_fixed: number;
  avg_generation_seconds: number;
  agent_performance: {
    role: AgentRole;
    success_rate: number;
    avg_seconds: number;
    runs: number;
  }[];
  projects_by_kind: Record<string, number>;
  activity_last_14_days: { date: string; projects: number }[];
}

export const AGENT_META: Record<
  AgentRole,
  { label: string; emoji: string; color: string; blurb: string }
> = {
  product_manager: {
    label: "Product Manager",
    emoji: "🧭",
    color: "#a78bfa",
    blurb: "Requirements, milestones, PRD & user stories",
  },
  architect: {
    label: "System Architect",
    emoji: "🏛️",
    color: "#60a5fa",
    blurb: "Architecture, APIs, database design & scale plan",
  },
  designer: {
    label: "UI Designer",
    emoji: "🎨",
    color: "#f472b6",
    blurb: "Design system, wireframes & component tree",
  },
  backend: {
    label: "Backend Engineer",
    emoji: "⚙️",
    color: "#34d399",
    blurb: "APIs, services, models & authentication",
  },
  frontend: {
    label: "Frontend Engineer",
    emoji: "💻",
    color: "#22d3ee",
    blurb: "Responsive UI, state management & pages",
  },
  qa: {
    label: "QA Engineer",
    emoji: "🧪",
    color: "#fbbf24",
    blurb: "Bug detection, test cases & fix recommendations",
  },
};

export const AGENT_ORDER: AgentRole[] = [
  "product_manager",
  "architect",
  "designer",
  "backend",
  "frontend",
  "qa",
];

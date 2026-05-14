import { Badge } from "@/components/ui/badge";
import type { ProjectStatus, AgentStatus } from "@/lib/types";

const PROJECT_VARIANT: Record<ProjectStatus, "default" | "secondary" | "success" | "warning" | "danger"> = {
  draft: "secondary",
  planning: "warning",
  generating: "warning",
  completed: "success",
  failed: "danger",
  archived: "secondary",
};

const AGENT_VARIANT: Record<AgentStatus, "default" | "secondary" | "success" | "warning" | "danger"> = {
  pending: "secondary",
  running: "warning",
  completed: "success",
  failed: "danger",
  skipped: "secondary",
};

export function ProjectStatusBadge({ status }: { status: ProjectStatus }) {
  return <Badge variant={PROJECT_VARIANT[status]} className="capitalize">{status}</Badge>;
}

export function AgentStatusBadge({ status }: { status: AgentStatus }) {
  return <Badge variant={AGENT_VARIANT[status]} className="capitalize">{status}</Badge>;
}

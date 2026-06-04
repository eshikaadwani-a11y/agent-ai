"use client";

import { motion, AnimatePresence } from "framer-motion";
import { Check, Loader2, Circle, X, FileCode2 } from "lucide-react";
import { Progress } from "@/components/ui/progress";
import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";
import { AGENT_META, AGENT_ORDER } from "@/lib/types";
import type { AgentRole, AgentRun, AgentStatus } from "@/lib/types";
import type { StreamState } from "@/hooks/useProjectStream";

interface Props {
  agents: AgentRun[];
  live: StreamState;
}

function statusFor(
  role: AgentRole,
  agents: AgentRun[],
  live: StreamState,
): { status: AgentStatus; progress: number } {
  const fromLive = live.agentStatus[role];
  if (fromLive) return fromLive;
  const run = agents.find((a) => a.role === role);
  return { status: run?.status ?? "pending", progress: run?.progress ?? 0 };
}

function StatusIcon({ status }: { status: AgentStatus }) {
  if (status === "completed")
    return <Check className="size-4 text-success" />;
  if (status === "running")
    return <Loader2 className="size-4 animate-spin text-warning" />;
  if (status === "failed") return <X className="size-4 text-danger" />;
  return <Circle className="size-3.5 text-muted-foreground" />;
}

export function AgentTimeline({ agents, live }: Props) {
  return (
    <div className="space-y-3">
      {AGENT_ORDER.map((role, idx) => {
        const meta = AGENT_META[role];
        const { status, progress } = statusFor(role, agents, live);
        const run = agents.find((a) => a.role === role);
        const liveLogs = live.logs.filter((l) => l.role === role);
        const logs = liveLogs.length
          ? liveLogs.map((l) => l.message)
          : (run?.logs ?? []).map((l) => l.message);
        const artifacts = run?.artifacts ?? [];
        const active = status === "running";

        return (
          <div key={role} className="relative">
            {idx < AGENT_ORDER.length - 1 && (
              <span className="absolute left-[22px] top-12 h-[calc(100%-1rem)] w-px bg-white/10" />
            )}
            <motion.div
              initial={{ opacity: 0, x: -8 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: idx * 0.04 }}
              className={cn(
                "rounded-xl border p-4 transition-colors",
                active
                  ? "border-warning/40 bg-warning/[0.04]"
                  : status === "completed"
                    ? "border-success/25 bg-success/[0.03]"
                    : "border-white/10 bg-card/40",
              )}
            >
              <div className="flex items-center gap-3">
                <div
                  className={cn(
                    "grid size-11 shrink-0 place-items-center rounded-lg text-xl",
                    active && "animate-pulse-ring",
                  )}
                  style={{ backgroundColor: `${meta.color}1a` }}
                >
                  {meta.emoji}
                </div>
                <div className="min-w-0 flex-1">
                  <div className="flex items-center gap-2">
                    <h3 className="font-medium">{meta.label}</h3>
                    <StatusIcon status={status} />
                  </div>
                  <p className="truncate text-xs text-muted-foreground">
                    {meta.blurb}
                  </p>
                </div>
                <span className="shrink-0 text-xs tabular-nums text-muted-foreground">
                  {Math.round(progress)}%
                </span>
              </div>

              {(active || progress > 0) && (
                <Progress value={progress} className="mt-3" />
              )}

              {/* Logs */}
              <AnimatePresence>
                {logs.length > 0 && (active || status === "completed") && (
                  <motion.div
                    initial={{ opacity: 0, height: 0 }}
                    animate={{ opacity: 1, height: "auto" }}
                    exit={{ opacity: 0, height: 0 }}
                    className="mt-3 space-y-1 overflow-hidden rounded-lg bg-black/30 p-3 font-mono text-xs text-muted-foreground"
                  >
                    {logs.slice(-5).map((line, i) => (
                      <div key={i} className="flex gap-2">
                        <span className="text-primary">›</span>
                        <span>{line}</span>
                      </div>
                    ))}
                  </motion.div>
                )}
              </AnimatePresence>

              {/* Artifacts */}
              {artifacts.length > 0 && (
                <div className="mt-3 flex flex-wrap gap-2">
                  {artifacts.map((a) => (
                    <Badge key={a.id} variant="outline" className="gap-1">
                      <FileCode2 className="size-3" />
                      {a.title}
                    </Badge>
                  ))}
                </div>
              )}
            </motion.div>
          </div>
        );
      })}
    </div>
  );
}

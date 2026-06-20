"use client";

import { useQuery } from "@tanstack/react-query";
import {
  BarChart,
  Bar,
  ResponsiveContainer,
  XAxis,
  Tooltip,
} from "recharts";
import { FolderGit2, FileCode2, Cpu, Bug, Gauge } from "lucide-react";
import { Card } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { Skeleton } from "@/components/ui/skeleton";
import { api } from "@/lib/api";
import { AGENT_META } from "@/lib/types";

export default function AnalyticsPage() {
  const { data, isLoading } = useQuery({
    queryKey: ["analytics"],
    queryFn: api.analytics,
    refetchInterval: 5000,
  });

  if (isLoading || !data) {
    return (
      <div className="mx-auto max-w-6xl px-6 py-8 space-y-4">
        <Skeleton className="h-10 w-64" />
        <Skeleton className="h-40 w-full" />
      </div>
    );
  }

  const kpis = [
    { label: "Projects generated", value: data.projects_generated, icon: FolderGit2 },
    { label: "Files generated", value: data.files_generated, icon: FileCode2 },
    { label: "Tokens consumed", value: data.tokens_consumed, icon: Cpu },
    { label: "Bugs fixed", value: data.bugs_fixed, icon: Bug },
    { label: "Success rate", value: `${data.success_rate}%`, icon: Gauge },
  ];

  return (
    <div className="mx-auto max-w-6xl px-6 py-8">
      <h1 className="text-2xl font-semibold tracking-tight">Analytics</h1>
      <p className="text-sm text-muted-foreground">Platform usage and agent performance.</p>

      <div className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
        {kpis.map((k) => (
          <Card key={k.label} className="p-5">
            <div className="flex items-center justify-between">
              <span className="text-xs text-muted-foreground">{k.label}</span>
              <k.icon className="size-4 text-primary" />
            </div>
            <p className="mt-2 text-2xl font-semibold tabular-nums">
              {typeof k.value === "number" ? k.value.toLocaleString() : k.value}
            </p>
          </Card>
        ))}
      </div>

      <div className="mt-6 grid gap-6 lg:grid-cols-2">
        <Card className="p-5">
          <h3 className="font-medium">Projects — last 14 days</h3>
          <div className="mt-4 h-56">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.activity_last_14_days}>
                <XAxis
                  dataKey="date"
                  tick={{ fontSize: 10, fill: "hsl(240 5% 60%)" }}
                  tickFormatter={(d: string) => d.slice(5)}
                  interval={2}
                />
                <Tooltip
                  contentStyle={{
                    background: "hsl(240 8% 8%)",
                    border: "1px solid hsl(240 6% 16%)",
                    borderRadius: 8,
                    fontSize: 12,
                  }}
                />
                <Bar dataKey="projects" radius={[4, 4, 0, 0]} fill="hsl(245 80% 64%)" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Card>

        <Card className="p-5">
          <h3 className="font-medium">Agent performance</h3>
          <div className="mt-4 space-y-3">
            {data.agent_performance.map((a) => (
              <div key={a.role}>
                <div className="flex items-center justify-between text-sm">
                  <span className="flex items-center gap-2">
                    <span>{AGENT_META[a.role].emoji}</span>
                    {AGENT_META[a.role].label}
                  </span>
                  <span className="text-xs tabular-nums text-muted-foreground">
                    {a.success_rate}% · {a.avg_seconds}s avg
                  </span>
                </div>
                <Progress value={a.success_rate} className="mt-1.5" />
              </div>
            ))}
          </div>
        </Card>
      </div>

      <Card className="mt-6 p-5">
        <h3 className="font-medium">Projects by type</h3>
        <div className="mt-4 flex flex-wrap gap-4">
          {Object.entries(data.projects_by_kind).map(([kind, count], i) => (
            <div key={kind} className="flex items-center gap-2">
              <span
                className="size-3 rounded-full"
                style={{ backgroundColor: COLORS[i % COLORS.length] }}
              />
              <span className="text-sm capitalize">{kind.replace("_", " ")}</span>
              <span className="text-sm font-medium tabular-nums">{count}</span>
            </div>
          ))}
        </div>
      </Card>
    </div>
  );
}

const COLORS = ["#6366f1", "#22d3ee", "#f472b6", "#34d399", "#fbbf24", "#a78bfa"];

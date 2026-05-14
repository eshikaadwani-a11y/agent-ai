"use client";

import { useState } from "react";
import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { motion } from "framer-motion";
import {
  Plus,
  Sparkles,
  FolderGit2,
  Activity,
  CheckCircle2,
  ArrowUpRight,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { Progress } from "@/components/ui/progress";
import { ProjectStatusBadge } from "@/components/status-badge";
import { NewProjectDialog } from "@/components/new-project-dialog";
import { api } from "@/lib/api";
import { relativeTime } from "@/lib/utils";

export default function Overview() {
  const [open, setOpen] = useState(false);
  const { data: projects, isLoading } = useQuery({
    queryKey: ["projects"],
    queryFn: api.listProjects,
    refetchInterval: 4000,
  });
  const { data: analytics } = useQuery({
    queryKey: ["analytics"],
    queryFn: api.analytics,
  });

  const stats = [
    { label: "Projects", value: analytics?.projects_generated ?? 0, icon: FolderGit2 },
    { label: "Files generated", value: analytics?.files_generated ?? 0, icon: Sparkles },
    { label: "Lines of code", value: analytics?.lines_of_code ?? 0, icon: Activity },
    { label: "Bugs fixed", value: analytics?.bugs_fixed ?? 0, icon: CheckCircle2 },
  ];

  return (
    <div className="mx-auto max-w-6xl px-6 py-8">
      <NewProjectDialog open={open} onOpenChange={setOpen} />

      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight">Workspace</h1>
          <p className="text-sm text-muted-foreground">
            Generate and orchestrate your software projects.
          </p>
        </div>
        <Button onClick={() => setOpen(true)} className="glow">
          <Plus className="size-4" /> New project
        </Button>
      </div>

      {/* Stats */}
      <div className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {stats.map((s, i) => (
          <motion.div
            key={s.label}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.05 }}
          >
            <Card className="p-5">
              <div className="flex items-center justify-between">
                <span className="text-sm text-muted-foreground">{s.label}</span>
                <s.icon className="size-4 text-primary" />
              </div>
              <p className="mt-2 text-3xl font-semibold tabular-nums">
                {s.value.toLocaleString()}
              </p>
            </Card>
          </motion.div>
        ))}
      </div>

      {/* Recent projects */}
      <div className="mt-10 flex items-center justify-between">
        <h2 className="text-lg font-semibold">Recent projects</h2>
        <Link
          href="/dashboard/projects"
          className="flex items-center gap-1 text-sm text-muted-foreground hover:text-foreground"
        >
          View all <ArrowUpRight className="size-3.5" />
        </Link>
      </div>

      <div className="mt-4 space-y-3">
        {isLoading &&
          Array.from({ length: 3 }).map((_, i) => (
            <Skeleton key={i} className="h-20 w-full" />
          ))}

        {!isLoading && projects?.length === 0 && (
          <Card className="flex flex-col items-center justify-center gap-3 p-12 text-center">
            <Sparkles className="size-8 text-primary" />
            <div>
              <p className="font-medium">No projects yet</p>
              <p className="text-sm text-muted-foreground">
                Describe an app and watch the agents build it.
              </p>
            </div>
            <Button onClick={() => setOpen(true)}>
              <Plus className="size-4" /> Create your first project
            </Button>
          </Card>
        )}

        {projects?.map((p) => (
          <Link key={p.id} href={`/dashboard/projects/${p.id}`}>
            <Card className="group p-5 transition-colors hover:border-primary/40">
              <div className="flex items-center justify-between gap-4">
                <div className="min-w-0">
                  <div className="flex items-center gap-2">
                    <h3 className="truncate font-medium">{p.name}</h3>
                    <ProjectStatusBadge status={p.status} />
                  </div>
                  <p className="mt-1 truncate text-sm text-muted-foreground">
                    {p.prompt}
                  </p>
                </div>
                <span className="shrink-0 text-xs text-muted-foreground">
                  {relativeTime(p.created_at)}
                </span>
              </div>
              {(p.status === "generating" || p.status === "planning") && (
                <Progress value={p.progress} className="mt-3" />
              )}
            </Card>
          </Link>
        ))}
      </div>
    </div>
  );
}

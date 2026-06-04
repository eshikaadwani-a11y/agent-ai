"use client";

import { use, useMemo, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { motion } from "framer-motion";
import {
  FileCode2,
  ListTree,
  ScrollText,
  History,
  RefreshCw,
  Wifi,
  WifiOff,
} from "lucide-react";
import { Card } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { Tabs, TabsList, TabsTrigger, TabsContent } from "@/components/ui/tabs";
import { Skeleton } from "@/components/ui/skeleton";
import { ProjectStatusBadge } from "@/components/status-badge";
import { AgentTimeline } from "@/components/agent-timeline";
import { useProjectStream } from "@/hooks/useProjectStream";
import { api } from "@/lib/api";
import { formatBytes, relativeTime } from "@/lib/utils";
import { AGENT_META } from "@/lib/types";

export default function Workspace({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const [selectedFile, setSelectedFile] = useState<string | null>(null);

  const { data: project, isLoading } = useQuery({
    queryKey: ["project", id],
    queryFn: () => api.getProject(id),
    refetchInterval: (q) =>
      ["completed", "failed"].includes(q.state.data?.status ?? "") ? false : 2500,
  });

  const live = useProjectStream(id, true);

  const progress = live.projectProgress || project?.progress || 0;
  const files = project?.files ?? [];
  const activeFile = useMemo(
    () => files.find((f) => f.id === selectedFile) ?? files[0],
    [files, selectedFile],
  );

  if (isLoading || !project) {
    return (
      <div className="mx-auto max-w-6xl px-6 py-8 space-y-4">
        <Skeleton className="h-10 w-64" />
        <Skeleton className="h-40 w-full" />
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-6xl px-6 py-8">
      {/* Header */}
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <div className="flex items-center gap-3">
            <h1 className="text-2xl font-semibold tracking-tight">{project.name}</h1>
            <ProjectStatusBadge status={project.status} />
            <span
              className="flex items-center gap-1 text-xs text-muted-foreground"
              title={live.connected ? "Live" : "Reconnecting"}
            >
              {live.connected ? (
                <Wifi className="size-3.5 text-success" />
              ) : (
                <WifiOff className="size-3.5" />
              )}
            </span>
          </div>
          <p className="mt-1 max-w-2xl text-sm text-muted-foreground">
            {project.prompt}
          </p>
        </div>
      </div>

      {/* Overall progress */}
      <Card className="mt-6 p-5">
        <div className="flex items-center justify-between text-sm">
          <span className="text-muted-foreground">Overall progress</span>
          <span className="tabular-nums font-medium">{Math.round(progress)}%</span>
        </div>
        <Progress value={progress} className="mt-3 h-2" />
        <div className="mt-3 flex gap-4 text-xs text-muted-foreground">
          <span>{files.length} files generated</span>
          <span>·</span>
          <span>
            {project.agents?.filter((a) => a.status === "completed").length ?? 0}/6
            agents complete
          </span>
        </div>
      </Card>

      {/* Tabs */}
      <Tabs defaultValue="agents" className="mt-6">
        <TabsList>
          <TabsTrigger value="agents">
            <ListTree className="size-4" /> Agents
          </TabsTrigger>
          <TabsTrigger value="files">
            <FileCode2 className="size-4" /> Files ({files.length})
          </TabsTrigger>
          <TabsTrigger value="artifacts">
            <ScrollText className="size-4" /> Artifacts
          </TabsTrigger>
          <TabsTrigger value="activity">
            <History className="size-4" /> Activity
          </TabsTrigger>
        </TabsList>

        {/* Agents timeline */}
        <TabsContent value="agents">
          <AgentTimeline agents={project.agents ?? []} live={live} />
        </TabsContent>

        {/* Files */}
        <TabsContent value="files">
          {files.length === 0 ? (
            <EmptyState icon={FileCode2} label="No files generated yet" />
          ) : (
            <div className="grid gap-4 lg:grid-cols-[260px_1fr]">
              <Card className="max-h-[560px] overflow-y-auto scrollbar-thin p-2">
                {files.map((f) => (
                  <button
                    key={f.id}
                    onClick={() => setSelectedFile(f.id)}
                    className={`flex w-full items-center gap-2 rounded-md px-2 py-1.5 text-left text-xs transition-colors ${
                      activeFile?.id === f.id
                        ? "bg-primary/15 text-primary"
                        : "text-muted-foreground hover:bg-white/5"
                    }`}
                  >
                    <FileCode2 className="size-3.5 shrink-0" />
                    <span className="truncate font-mono">{f.path}</span>
                  </button>
                ))}
              </Card>
              <Card className="overflow-hidden">
                {activeFile && (
                  <>
                    <div className="flex items-center justify-between border-b border-white/10 px-4 py-2 text-xs text-muted-foreground">
                      <span className="font-mono">{activeFile.path}</span>
                      <span>{formatBytes(activeFile.bytes)}</span>
                    </div>
                    <pre className="max-h-[500px] overflow-auto scrollbar-thin p-4 text-xs leading-relaxed">
                      <code className="font-mono">{activeFile.content}</code>
                    </pre>
                  </>
                )}
              </Card>
            </div>
          )}
        </TabsContent>

        {/* Artifacts */}
        <TabsContent value="artifacts">
          <div className="space-y-4">
            {(project.agents ?? []).flatMap((agent) =>
              agent.artifacts.map((art) => (
                <Card key={art.id} className="p-5">
                  <div className="mb-2 flex items-center gap-2">
                    <span>{AGENT_META[agent.role].emoji}</span>
                    <h3 className="font-medium">{art.title}</h3>
                  </div>
                  <pre className="max-h-72 overflow-auto scrollbar-thin whitespace-pre-wrap rounded-lg bg-black/30 p-4 text-xs leading-relaxed text-muted-foreground">
                    {art.content}
                  </pre>
                </Card>
              )),
            )}
            {(project.agents ?? []).every((a) => a.artifacts.length === 0) && (
              <EmptyState icon={ScrollText} label="Artifacts will appear as agents finish" />
            )}
          </div>
        </TabsContent>

        {/* Activity */}
        <TabsContent value="activity">
          <Card className="p-2">
            {(project.activity ?? []).length === 0 && (
              <EmptyState icon={History} label="No activity yet" />
            )}
            {(project.activity ?? []).map((a) => (
              <motion.div
                key={a.id}
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                className="flex items-center justify-between gap-4 rounded-md px-3 py-2.5 hover:bg-white/5"
              >
                <div className="flex items-center gap-3">
                  <RefreshCw className="size-3.5 text-muted-foreground" />
                  <span className="text-sm">{a.message}</span>
                </div>
                <span className="text-xs text-muted-foreground">
                  {relativeTime(a.created_at)}
                </span>
              </motion.div>
            ))}
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
}

function EmptyState({
  icon: Icon,
  label,
}: {
  icon: React.ComponentType<{ className?: string }>;
  label: string;
}) {
  return (
    <Card className="flex flex-col items-center justify-center gap-2 p-12 text-center text-muted-foreground">
      <Icon className="size-7" />
      <p className="text-sm">{label}</p>
    </Card>
  );
}

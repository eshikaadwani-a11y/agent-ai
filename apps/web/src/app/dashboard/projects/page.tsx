"use client";

import { useState } from "react";
import Link from "next/link";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Plus, Trash2, Sparkles } from "lucide-react";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { Progress } from "@/components/ui/progress";
import { Input } from "@/components/ui/input";
import { ProjectStatusBadge } from "@/components/status-badge";
import { NewProjectDialog } from "@/components/new-project-dialog";
import { api } from "@/lib/api";
import { relativeTime } from "@/lib/utils";

export default function ProjectsPage() {
  const [open, setOpen] = useState(false);
  const [search, setSearch] = useState("");
  const qc = useQueryClient();

  const { data: projects, isLoading } = useQuery({
    queryKey: ["projects"],
    queryFn: api.listProjects,
    refetchInterval: 4000,
  });

  const del = useMutation({
    mutationFn: (id: string) => api.deleteProject(id),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["projects"] });
      toast.success("Project deleted");
    },
  });

  const filtered = projects?.filter(
    (p) =>
      p.name.toLowerCase().includes(search.toLowerCase()) ||
      p.prompt.toLowerCase().includes(search.toLowerCase()),
  );

  return (
    <div className="mx-auto max-w-6xl px-6 py-8">
      <NewProjectDialog open={open} onOpenChange={setOpen} />

      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold tracking-tight">Projects</h1>
        <Button onClick={() => setOpen(true)} className="glow">
          <Plus className="size-4" /> New project
        </Button>
      </div>

      <Input
        placeholder="Search projects…"
        value={search}
        onChange={(e) => setSearch(e.target.value)}
        className="mt-6 max-w-sm"
      />

      <div className="mt-4 grid gap-3 sm:grid-cols-2">
        {isLoading &&
          Array.from({ length: 4 }).map((_, i) => (
            <Skeleton key={i} className="h-28 w-full" />
          ))}

        {!isLoading && filtered?.length === 0 && (
          <Card className="col-span-full flex flex-col items-center gap-3 p-12 text-center">
            <Sparkles className="size-8 text-primary" />
            <p className="text-sm text-muted-foreground">No projects found.</p>
          </Card>
        )}

        {filtered?.map((p) => (
          <Card key={p.id} className="group relative p-5 transition-colors hover:border-primary/40">
            <Link href={`/dashboard/projects/${p.id}`} className="block">
              <div className="flex items-center gap-2">
                <h3 className="truncate font-medium">{p.name}</h3>
                <ProjectStatusBadge status={p.status} />
              </div>
              <p className="mt-1 line-clamp-2 text-sm text-muted-foreground">
                {p.prompt}
              </p>
              {(p.status === "generating" || p.status === "planning") && (
                <Progress value={p.progress} className="mt-3" />
              )}
              <p className="mt-3 text-xs text-muted-foreground">
                {relativeTime(p.created_at)}
              </p>
            </Link>
            <button
              onClick={(e) => {
                e.preventDefault();
                del.mutate(p.id);
              }}
              className="absolute right-4 top-4 rounded-md p-1.5 text-muted-foreground opacity-0 transition hover:bg-danger/15 hover:text-danger group-hover:opacity-100"
              aria-label="Delete project"
            >
              <Trash2 className="size-4" />
            </button>
          </Card>
        ))}
      </div>
    </div>
  );
}

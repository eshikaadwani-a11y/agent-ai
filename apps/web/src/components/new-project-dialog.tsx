"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { motion } from "framer-motion";
import { Sparkles, Loader2 } from "lucide-react";
import { toast } from "sonner";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogDescription,
} from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { Badge } from "@/components/ui/badge";
import { api } from "@/lib/api";
import type { ProjectKind } from "@/lib/types";

const KINDS: { value: ProjectKind; label: string }[] = [
  { value: "saas", label: "SaaS App" },
  { value: "ecommerce", label: "E-commerce" },
  { value: "social", label: "Social Network" },
  { value: "learning", label: "Learning Platform" },
  { value: "ai_tool", label: "AI Tool" },
  { value: "dashboard", label: "Dashboard" },
  { value: "crm", label: "CRM" },
];

const EXAMPLES = [
  "Build a food delivery app for college students.",
  "Create a CRM for a small real-estate agency.",
  "A social network for indie game developers.",
];

export function NewProjectDialog({
  open,
  onOpenChange,
}: {
  open: boolean;
  onOpenChange: (open: boolean) => void;
}) {
  const [prompt, setPrompt] = useState("");
  const [kind, setKind] = useState<ProjectKind>("saas");
  const router = useRouter();
  const qc = useQueryClient();

  const mutation = useMutation({
    mutationFn: () => api.createProject({ prompt, kind, auto_start: true }),
    onSuccess: (project) => {
      qc.invalidateQueries({ queryKey: ["projects"] });
      onOpenChange(false);
      setPrompt("");
      toast.success("Project created — agents are starting");
      router.push(`/dashboard/projects/${project.id}`);
    },
    onError: (e: Error) => toast.error(e.message),
  });

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-xl">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2">
            <Sparkles className="size-5 text-primary" /> New project
          </DialogTitle>
          <DialogDescription>
            Describe what you want to build. The agent team takes it from here.
          </DialogDescription>
        </DialogHeader>

        <div className="mt-4 space-y-4">
          <Textarea
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            placeholder="Build me a food delivery application for college students…"
            className="min-h-28 text-base"
            autoFocus
          />

          <div className="flex flex-wrap gap-2">
            {EXAMPLES.map((ex) => (
              <button
                key={ex}
                onClick={() => setPrompt(ex)}
                className="rounded-full border border-white/10 bg-white/5 px-3 py-1 text-xs text-muted-foreground transition hover:text-foreground"
              >
                {ex}
              </button>
            ))}
          </div>

          <div>
            <p className="mb-2 text-xs font-medium text-muted-foreground">
              Project type
            </p>
            <div className="flex flex-wrap gap-2">
              {KINDS.map((k) => (
                <button key={k.value} onClick={() => setKind(k.value)}>
                  <Badge variant={kind === k.value ? "default" : "secondary"}>
                    {k.label}
                  </Badge>
                </button>
              ))}
            </div>
          </div>

          <motion.div whileTap={{ scale: 0.98 }}>
            <Button
              className="w-full glow"
              size="lg"
              disabled={prompt.trim().length < 8 || mutation.isPending}
              onClick={() => mutation.mutate()}
            >
              {mutation.isPending ? (
                <>
                  <Loader2 className="size-4 animate-spin" /> Spinning up agents…
                </>
              ) : (
                <>
                  <Sparkles className="size-4" /> Generate with AI
                </>
              )}
            </Button>
          </motion.div>
        </div>
      </DialogContent>
    </Dialog>
  );
}

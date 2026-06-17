"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Rocket, Copy, Check, Server, Globe } from "lucide-react";
import { toast } from "sonner";
import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { api } from "@/lib/api";

export default function DeployPage() {
  const { data: plan, isLoading } = useQuery({
    queryKey: ["deployment-plan"],
    queryFn: () => api.deploymentPlan(),
  });
  const [copied, setCopied] = useState<string | null>(null);

  const copy = (key: string, content: string) => {
    navigator.clipboard.writeText(content);
    setCopied(key);
    toast.success("Copied to clipboard");
    setTimeout(() => setCopied(null), 1500);
  };

  if (isLoading || !plan) {
    return (
      <div className="mx-auto max-w-5xl px-6 py-8 space-y-4">
        <Skeleton className="h-10 w-64" />
        <Skeleton className="h-40 w-full" />
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-5xl px-6 py-8">
      <h1 className="text-2xl font-semibold tracking-tight">Deployment engine</h1>
      <p className="text-sm text-muted-foreground">{plan.summary}</p>

      <div className="mt-6 flex flex-wrap gap-3">
        <Badge variant="default" className="gap-1.5 px-3 py-1">
          <Globe className="size-3.5" /> Frontend → {plan.frontend_target}
        </Badge>
        <Badge variant="default" className="gap-1.5 px-3 py-1">
          <Server className="size-3.5" /> Backend → {plan.backend_target}
        </Badge>
      </div>

      <div className="mt-8 grid gap-6 lg:grid-cols-2">
        <Card className="p-5">
          <h3 className="flex items-center gap-2 font-medium">
            <Rocket className="size-4 text-primary" /> Deployment steps
          </h3>
          <ol className="mt-3 space-y-2 text-sm text-muted-foreground">
            {plan.steps.map((s, i) => (
              <li key={i} className="flex gap-2">
                <span className="text-primary">{i + 1}.</span> {s}
              </li>
            ))}
          </ol>
        </Card>

        <Card className="p-5">
          <h3 className="font-medium">Environment variables</h3>
          <div className="mt-3 space-y-2">
            {plan.env_vars.map((e) => (
              <div key={e.key} className="text-sm">
                <div className="flex items-center gap-2">
                  <code className="font-mono text-primary">{e.key}</code>
                  {e.required && <Badge variant="warning">required</Badge>}
                </div>
                <p className="text-xs text-muted-foreground">{e.description}</p>
              </div>
            ))}
          </div>
        </Card>
      </div>

      <h3 className="mt-8 font-medium">Generated config files</h3>
      <div className="mt-3 space-y-4">
        {plan.artifacts.map((a) => (
          <Card key={a.filename} className="overflow-hidden">
            <div className="flex items-center justify-between border-b border-white/10 px-4 py-2">
              <div>
                <code className="font-mono text-sm">{a.filename}</code>
                <p className="text-xs text-muted-foreground">{a.description}</p>
              </div>
              <button
                onClick={() => copy(a.filename, a.content)}
                className="rounded-md p-1.5 text-muted-foreground transition hover:bg-white/5 hover:text-foreground"
              >
                {copied === a.filename ? (
                  <Check className="size-4 text-success" />
                ) : (
                  <Copy className="size-4" />
                )}
              </button>
            </div>
            <pre className="max-h-60 overflow-auto scrollbar-thin p-4 text-xs">
              <code className="font-mono">{a.content}</code>
            </pre>
          </Card>
        ))}
      </div>
    </div>
  );
}

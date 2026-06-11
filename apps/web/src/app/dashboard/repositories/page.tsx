"use client";

import { useState } from "react";
import { useMutation } from "@tanstack/react-query";
import { GitBranch, Loader2, ShieldAlert, Lightbulb, FileText } from "lucide-react";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { api, type RepositoryAnalysis } from "@/lib/api";

const SEV: Record<string, "danger" | "warning" | "secondary"> = {
  critical: "danger",
  high: "danger",
  medium: "warning",
  low: "secondary",
};

export default function RepositoriesPage() {
  const [url, setUrl] = useState("");
  const [analysis, setAnalysis] = useState<RepositoryAnalysis | null>(null);

  const run = useMutation({
    mutationFn: async () => {
      const repo = await api.addRepository({ url });
      return api.analyzeRepository(repo.id);
    },
    onSuccess: (data) => {
      setAnalysis(data);
      toast.success("Repository analyzed");
    },
    onError: (e: Error) => toast.error(e.message),
  });

  return (
    <div className="mx-auto max-w-5xl px-6 py-8">
      <h1 className="text-2xl font-semibold tracking-tight">Repository intelligence</h1>
      <p className="text-sm text-muted-foreground">
        Analyze a GitHub repo: architecture, docs, dependencies, and security.
      </p>

      <Card className="mt-6 p-5">
        <div className="flex flex-col gap-3 sm:flex-row">
          <div className="flex flex-1 items-center gap-2 rounded-lg border border-white/10 bg-white/5 px-3">
            <GitBranch className="size-4 text-muted-foreground" />
            <Input
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              placeholder="https://github.com/owner/repo"
              className="border-0 bg-transparent px-0 focus-visible:ring-0"
            />
          </div>
          <Button
            onClick={() => run.mutate()}
            disabled={!url || run.isPending}
            className="glow"
          >
            {run.isPending ? (
              <>
                <Loader2 className="size-4 animate-spin" /> Analyzing…
              </>
            ) : (
              "Analyze"
            )}
          </Button>
        </div>
      </Card>

      {analysis && (
        <div className="mt-6 space-y-4">
          <Card className="p-5">
            <h3 className="font-medium">Summary</h3>
            <p className="mt-2 text-sm text-muted-foreground">{analysis.summary}</p>
            <div className="mt-3 flex flex-wrap gap-2">
              {Object.entries(analysis.languages).map(([lang, pct]) => (
                <Badge key={lang} variant="secondary">
                  {lang} · {pct}%
                </Badge>
              ))}
            </div>
          </Card>

          <Card className="p-5">
            <h3 className="flex items-center gap-2 font-medium">
              <FileText className="size-4 text-primary" /> Architecture
            </h3>
            <p className="mt-2 text-sm text-muted-foreground">{analysis.architecture}</p>
          </Card>

          <div className="grid gap-4 md:grid-cols-2">
            <Card className="p-5">
              <h3 className="flex items-center gap-2 font-medium">
                <Lightbulb className="size-4 text-warning" /> Improvements
              </h3>
              <ul className="mt-3 space-y-2 text-sm">
                {analysis.improvements.map((imp, i) => (
                  <li key={i} className="text-muted-foreground">
                    <span className="font-medium text-foreground">{imp.area}:</span>{" "}
                    {imp.suggestion}{" "}
                    <Badge variant="secondary">{imp.impact}</Badge>
                  </li>
                ))}
              </ul>
            </Card>

            <Card className="p-5">
              <h3 className="flex items-center gap-2 font-medium">
                <ShieldAlert className="size-4 text-danger" /> Security findings
              </h3>
              <ul className="mt-3 space-y-2 text-sm">
                {analysis.security_issues.map((s, i) => (
                  <li key={i} className="text-muted-foreground">
                    <Badge variant={SEV[s.severity] ?? "secondary"}>{s.severity}</Badge>{" "}
                    <span className="font-medium text-foreground">{s.title}</span> —{" "}
                    {s.recommendation}
                  </li>
                ))}
              </ul>
            </Card>
          </div>
        </div>
      )}
    </div>
  );
}

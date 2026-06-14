"use client";

import { useState } from "react";
import { useMutation } from "@tanstack/react-query";
import { Wand2, Loader2, GitCommitHorizontal } from "lucide-react";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Textarea } from "@/components/ui/textarea";
import { Input } from "@/components/ui/input";
import { api, type RefactorResult } from "@/lib/api";

const SAMPLE = `@app.get("/users")
def list_users():
    rows = db.execute("SELECT * FROM users").fetchall()
    return [dict(r) for r in rows]`;

export default function RefactorPage() {
  const [code, setCode] = useState(SAMPLE);
  const [instruction, setInstruction] = useState("Make this application scalable.");
  const [result, setResult] = useState<RefactorResult | null>(null);

  const run = useMutation({
    mutationFn: () => api.refactor({ code, instruction, language: "python" }),
    onSuccess: (data) => {
      setResult(data);
      toast.success("Refactor complete");
    },
    onError: (e: Error) => toast.error(e.message),
  });

  return (
    <div className="mx-auto max-w-5xl px-6 py-8">
      <h1 className="text-2xl font-semibold tracking-tight">Autonomous refactoring</h1>
      <p className="text-sm text-muted-foreground">
        Describe the improvement; get refactored code, an explanation, and a migration plan.
      </p>

      <Card className="mt-6 space-y-3 p-5">
        <Input
          value={instruction}
          onChange={(e) => setInstruction(e.target.value)}
          placeholder="e.g. Make this application scalable."
        />
        <Textarea
          value={code}
          onChange={(e) => setCode(e.target.value)}
          className="min-h-40 font-mono text-xs"
        />
        <Button onClick={() => run.mutate()} disabled={run.isPending} className="glow">
          {run.isPending ? (
            <>
              <Loader2 className="size-4 animate-spin" /> Refactoring…
            </>
          ) : (
            <>
              <Wand2 className="size-4" /> Refactor
            </>
          )}
        </Button>
      </Card>

      {result && (
        <div className="mt-6 space-y-4">
          <Card className="overflow-hidden">
            <div className="border-b border-white/10 px-4 py-2 text-xs text-muted-foreground">
              Refactored code
            </div>
            <pre className="max-h-72 overflow-auto scrollbar-thin p-4 text-xs">
              <code className="font-mono">{result.refactored_code}</code>
            </pre>
          </Card>

          <Card className="p-5">
            <h3 className="font-medium">Explanation</h3>
            <p className="mt-2 text-sm text-muted-foreground">{result.explanation}</p>
          </Card>

          <div className="grid gap-4 md:grid-cols-2">
            <Card className="p-5">
              <h3 className="font-medium">Key changes</h3>
              <ul className="mt-3 space-y-2 text-sm text-muted-foreground">
                {result.changes.map((c, i) => (
                  <li key={i}>
                    <span className="font-medium text-foreground">{c.title}</span> —{" "}
                    {c.rationale}
                  </li>
                ))}
              </ul>
            </Card>
            <Card className="p-5">
              <h3 className="flex items-center gap-2 font-medium">
                <GitCommitHorizontal className="size-4 text-primary" /> Migration plan
              </h3>
              <ol className="mt-3 space-y-2 text-sm text-muted-foreground">
                {result.migration_plan.map((step, i) => (
                  <li key={i}>{step}</li>
                ))}
              </ol>
            </Card>
          </div>
        </div>
      )}
    </div>
  );
}

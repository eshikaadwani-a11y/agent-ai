"use client";

import { Command } from "cmdk";
import { useRouter } from "next/navigation";
import { useEffect } from "react";
import {
  LayoutDashboard,
  Sparkles,
  GitBranch,
  Wand2,
  Rocket,
  BarChart3,
  Plus,
} from "lucide-react";
import { Dialog, DialogContent, DialogTitle } from "@/components/ui/dialog";
import { useCommandStore } from "@/store/command";

const ITEMS = [
  { icon: Plus, label: "New project", hint: "Generate from a prompt", href: "/dashboard?new=1" },
  { icon: LayoutDashboard, label: "Dashboard", href: "/dashboard" },
  { icon: Sparkles, label: "Projects", href: "/dashboard/projects" },
  { icon: GitBranch, label: "Repository understanding", href: "/dashboard/repositories" },
  { icon: Wand2, label: "Autonomous refactor", href: "/dashboard/refactor" },
  { icon: Rocket, label: "Deployment center", href: "/dashboard/deploy" },
  { icon: BarChart3, label: "Analytics", href: "/dashboard/analytics" },
];

export function CommandPalette() {
  const { open, setOpen, toggle } = useCommandStore();
  const router = useRouter();

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "k" && (e.metaKey || e.ctrlKey)) {
        e.preventDefault();
        toggle();
      }
    };
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [toggle]);

  const go = (href: string) => {
    setOpen(false);
    router.push(href);
  };

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogContent hideClose className="max-w-xl p-0 overflow-hidden">
        <DialogTitle className="sr-only">Command palette</DialogTitle>
        <Command className="bg-transparent" loop>
          <div className="flex items-center border-b border-white/10 px-4">
            <Sparkles className="size-4 text-primary" />
            <Command.Input
              autoFocus
              placeholder="Type a command or search…"
              className="w-full bg-transparent px-3 py-4 text-sm outline-none placeholder:text-muted-foreground"
            />
            <kbd className="rounded border border-white/10 bg-white/5 px-1.5 py-0.5 text-[10px] text-muted-foreground">
              ESC
            </kbd>
          </div>
          <Command.List className="max-h-80 overflow-y-auto scrollbar-thin p-2">
            <Command.Empty className="py-8 text-center text-sm text-muted-foreground">
              No results found.
            </Command.Empty>
            <Command.Group
              heading="Navigate"
              className="[&_[cmdk-group-heading]]:px-2 [&_[cmdk-group-heading]]:py-1.5 [&_[cmdk-group-heading]]:text-xs [&_[cmdk-group-heading]]:text-muted-foreground"
            >
              {ITEMS.map((item) => (
                <Command.Item
                  key={item.label}
                  value={item.label}
                  onSelect={() => go(item.href)}
                  className="flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm cursor-pointer data-[selected=true]:bg-white/10 transition-colors"
                >
                  <item.icon className="size-4 text-muted-foreground" />
                  <span>{item.label}</span>
                  {item.hint && (
                    <span className="ml-auto text-xs text-muted-foreground">
                      {item.hint}
                    </span>
                  )}
                </Command.Item>
              ))}
            </Command.Group>
          </Command.List>
        </Command>
      </DialogContent>
    </Dialog>
  );
}

"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  Sparkles,
  GitBranch,
  Wand2,
  Rocket,
  BarChart3,
  Search,
  Hammer,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { useCommandStore } from "@/store/command";
import { CommandPalette } from "@/components/command-palette";

const NAV = [
  { label: "Overview", href: "/dashboard", icon: LayoutDashboard },
  { label: "Projects", href: "/dashboard/projects", icon: Sparkles },
  { label: "Repositories", href: "/dashboard/repositories", icon: GitBranch },
  { label: "Refactor", href: "/dashboard/refactor", icon: Wand2 },
  { label: "Deploy", href: "/dashboard/deploy", icon: Rocket },
  { label: "Analytics", href: "/dashboard/analytics", icon: BarChart3 },
];

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const setOpen = useCommandStore((s) => s.setOpen);

  return (
    <div className="flex min-h-screen bg-background">
      <CommandPalette />

      {/* Sidebar */}
      <aside className="fixed inset-y-0 left-0 z-30 hidden w-64 flex-col border-r border-white/10 bg-card/40 backdrop-blur-xl lg:flex">
        <Link href="/" className="flex items-center gap-2.5 px-6 py-5">
          <div className="grid size-8 place-items-center rounded-lg bg-gradient-to-br from-primary to-accent">
            <Hammer className="size-4 text-white" />
          </div>
          <span className="text-lg font-semibold tracking-tight">ForgeOS</span>
        </Link>

        <nav className="flex-1 space-y-1 px-3 py-2">
          {NAV.map((item) => {
            const active =
              item.href === "/dashboard"
                ? pathname === item.href
                : pathname.startsWith(item.href);
            return (
              <Link
                key={item.href}
                href={item.href}
                className={cn(
                  "group flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors",
                  active
                    ? "bg-primary/15 text-primary"
                    : "text-muted-foreground hover:bg-white/5 hover:text-foreground",
                )}
              >
                <item.icon className="size-4" />
                {item.label}
              </Link>
            );
          })}
        </nav>

        <div className="border-t border-white/10 p-3">
          <div className="flex items-center gap-3 rounded-lg px-3 py-2">
            <div className="grid size-8 place-items-center rounded-full bg-gradient-to-br from-primary/40 to-accent/40 text-xs font-semibold">
              YOU
            </div>
            <div className="min-w-0">
              <p className="truncate text-sm font-medium">Founder</p>
              <p className="truncate text-xs text-muted-foreground">Pro workspace</p>
            </div>
          </div>
        </div>
      </aside>

      {/* Main */}
      <div className="flex flex-1 flex-col lg:pl-64">
        <header className="sticky top-0 z-20 flex h-16 items-center gap-4 border-b border-white/10 bg-background/70 px-6 backdrop-blur-xl">
          <button
            onClick={() => setOpen(true)}
            className="flex flex-1 items-center gap-3 rounded-lg border border-white/10 bg-white/5 px-3 py-2 text-sm text-muted-foreground transition-colors hover:border-white/20 max-w-md"
          >
            <Search className="size-4" />
            <span>Search or run a command…</span>
            <kbd className="ml-auto rounded border border-white/10 bg-white/5 px-1.5 py-0.5 text-[10px]">
              ⌘K
            </kbd>
          </button>
          <div className="ml-auto flex items-center gap-2 text-xs text-muted-foreground">
            <span className="flex items-center gap-1.5">
              <span className="size-2 animate-pulse rounded-full bg-success" />
              Agents online
            </span>
          </div>
        </header>

        <main className="flex-1">{children}</main>
      </div>
    </div>
  );
}

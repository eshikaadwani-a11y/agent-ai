"use client";

import Link from "next/link";
import { motion } from "framer-motion";
import {
  Hammer,
  ArrowRight,
  Sparkles,
  Boxes,
  GitBranch,
  Wand2,
  Rocket,
  Brain,
  ShieldCheck,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { AGENT_ORDER, AGENT_META } from "@/lib/types";

const FEATURES = [
  { icon: Sparkles, title: "Natural-language generation", desc: "Describe a product; get a planned, architected, code-generated app." },
  { icon: Boxes, title: "Six specialized agents", desc: "PM, Architect, Designer, Backend, Frontend & QA collaborate end-to-end." },
  { icon: Brain, title: "AI memory (RAG)", desc: "Agents remember your projects, preferences, and tech choices." },
  { icon: GitBranch, title: "Repo understanding", desc: "Upload a repo to get docs, architecture maps, and security findings." },
  { icon: Wand2, title: "Autonomous refactoring", desc: "“Make this scalable” → refactor, explanation, and a migration plan." },
  { icon: Rocket, title: "Deployment center", desc: "Dockerfiles, CI/CD, Railway + Vercel configs generated for you." },
];

const fade = {
  hidden: { opacity: 0, y: 16 },
  show: (i: number) => ({
    opacity: 1,
    y: 0,
    transition: { delay: i * 0.06, duration: 0.5, ease: "easeOut" },
  }),
};

export default function Landing() {
  return (
    <div className="relative min-h-screen overflow-hidden">
      <div className="aurora" />
      <div className="pointer-events-none absolute inset-0 bg-grid-pattern bg-[size:48px_48px] opacity-30 [mask-image:radial-gradient(ellipse_at_center,black,transparent_70%)]" />

      {/* Nav */}
      <header className="relative z-10 mx-auto flex max-w-6xl items-center justify-between px-6 py-6">
        <div className="flex items-center gap-2.5">
          <div className="grid size-8 place-items-center rounded-lg bg-gradient-to-br from-primary to-accent">
            <Hammer className="size-4 text-white" />
          </div>
          <span className="text-lg font-semibold tracking-tight">ForgeOS</span>
        </div>
        <nav className="hidden items-center gap-8 text-sm text-muted-foreground md:flex">
          <a href="#agents" className="transition-colors hover:text-foreground">Agents</a>
          <a href="#features" className="transition-colors hover:text-foreground">Features</a>
          <a href="#" className="transition-colors hover:text-foreground">Docs</a>
        </nav>
        <Button asChild size="sm">
          <Link href="/dashboard">
            Launch app <ArrowRight className="size-4" />
          </Link>
        </Button>
      </header>

      {/* Hero */}
      <section className="relative z-10 mx-auto max-w-4xl px-6 pt-20 pb-24 text-center">
        <motion.div
          initial="hidden"
          animate="show"
          variants={fade}
          custom={0}
          className="mx-auto mb-6 inline-flex items-center gap-2 rounded-full border border-white/10 bg-white/5 px-4 py-1.5 text-xs text-muted-foreground"
        >
          <span className="size-1.5 rounded-full bg-success animate-pulse" />
          Multi-agent engineering, live and autonomous
        </motion.div>

        <motion.h1
          initial="hidden"
          animate="show"
          variants={fade}
          custom={1}
          className="text-balance text-5xl font-bold leading-[1.05] tracking-tight md:text-7xl"
        >
          Ship software at the
          <br />
          <span className="text-gradient-brand">speed of thought.</span>
        </motion.h1>

        <motion.p
          initial="hidden"
          animate="show"
          variants={fade}
          custom={2}
          className="mx-auto mt-6 max-w-2xl text-balance text-lg text-muted-foreground"
        >
          Describe what you want to build. A team of specialized AI engineers
          plans, architects, designs, codes, and ships it — while you watch in
          real time.
        </motion.p>

        <motion.div
          initial="hidden"
          animate="show"
          variants={fade}
          custom={3}
          className="mt-10 flex flex-col items-center justify-center gap-3 sm:flex-row"
        >
          <Button asChild size="lg" className="glow">
            <Link href="/dashboard">
              Start building free <ArrowRight className="size-4" />
            </Link>
          </Button>
          <Button asChild size="lg" variant="outline">
            <a href="#agents">See the agents</a>
          </Button>
        </motion.div>

        {/* Prompt mock */}
        <motion.div
          initial="hidden"
          animate="show"
          variants={fade}
          custom={4}
          className="mx-auto mt-16 max-w-2xl glass rounded-2xl p-2 text-left shadow-2xl"
        >
          <div className="rounded-xl bg-black/40 p-5">
            <div className="flex items-center gap-2 text-xs text-muted-foreground">
              <span className="size-2.5 rounded-full bg-danger/70" />
              <span className="size-2.5 rounded-full bg-warning/70" />
              <span className="size-2.5 rounded-full bg-success/70" />
              <span className="ml-2">forgeos — new project</span>
            </div>
            <p className="mt-4 font-mono text-sm">
              <span className="text-primary">›</span> Build me a food delivery
              application for college students.
            </p>
            <div className="mt-4 flex flex-wrap gap-2">
              {AGENT_ORDER.map((role) => (
                <span
                  key={role}
                  className="rounded-md border border-white/10 bg-white/5 px-2 py-1 text-xs"
                  style={{ color: AGENT_META[role].color }}
                >
                  {AGENT_META[role].emoji} {AGENT_META[role].label}
                </span>
              ))}
            </div>
          </div>
        </motion.div>
      </section>

      {/* Agents */}
      <section id="agents" className="relative z-10 mx-auto max-w-6xl px-6 py-20">
        <div className="mb-12 text-center">
          <h2 className="text-3xl font-bold tracking-tight md:text-4xl">
            Your autonomous engineering team
          </h2>
          <p className="mt-3 text-muted-foreground">
            Six specialized agents, orchestrated as a LangGraph pipeline.
          </p>
        </div>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {AGENT_ORDER.map((role, i) => {
            const meta = AGENT_META[role];
            return (
              <motion.div
                key={role}
                initial="hidden"
                whileInView="show"
                viewport={{ once: true, margin: "-80px" }}
                variants={fade}
                custom={i}
                className="group glass rounded-xl p-6 transition-colors hover:bg-white/[0.06]"
              >
                <div
                  className="mb-4 grid size-11 place-items-center rounded-lg text-xl"
                  style={{ backgroundColor: `${meta.color}1a` }}
                >
                  {meta.emoji}
                </div>
                <h3 className="font-semibold">{meta.label}</h3>
                <p className="mt-1.5 text-sm text-muted-foreground">{meta.blurb}</p>
              </motion.div>
            );
          })}
        </div>
      </section>

      {/* Features */}
      <section id="features" className="relative z-10 mx-auto max-w-6xl px-6 py-20">
        <div className="mb-12 text-center">
          <h2 className="text-3xl font-bold tracking-tight md:text-4xl">
            Everything a product needs
          </h2>
        </div>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {FEATURES.map((f, i) => (
            <motion.div
              key={f.title}
              initial="hidden"
              whileInView="show"
              viewport={{ once: true, margin: "-80px" }}
              variants={fade}
              custom={i}
              className="glass rounded-xl p-6"
            >
              <f.icon className="size-6 text-primary" />
              <h3 className="mt-4 font-semibold">{f.title}</h3>
              <p className="mt-1.5 text-sm text-muted-foreground">{f.desc}</p>
            </motion.div>
          ))}
        </div>
      </section>

      {/* CTA */}
      <section className="relative z-10 mx-auto max-w-4xl px-6 py-24 text-center">
        <div className="glass-strong relative overflow-hidden rounded-3xl p-12">
          <div className="aurora opacity-60" />
          <ShieldCheck className="mx-auto size-10 text-accent" />
          <h2 className="mt-4 text-3xl font-bold tracking-tight md:text-4xl">
            From prompt to production.
          </h2>
          <p className="mx-auto mt-3 max-w-md text-muted-foreground">
            Plan, build, test, and deploy — all from one sentence.
          </p>
          <Button asChild size="lg" className="mt-8 glow">
            <Link href="/dashboard">
              Open the workspace <ArrowRight className="size-4" />
            </Link>
          </Button>
        </div>
      </section>

      <footer className="relative z-10 border-t border-white/10 py-8 text-center text-sm text-muted-foreground">
        Built with Next.js · FastAPI · LangGraph · PostgreSQL · ChromaDB — © ForgeOS
      </footer>
    </div>
  );
}

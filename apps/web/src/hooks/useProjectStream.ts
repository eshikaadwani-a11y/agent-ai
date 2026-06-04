"use client";

import { useEffect, useRef, useState } from "react";
import { projectSocketUrl } from "@/lib/api";
import type { AgentRole, AgentStatus, ProjectStatus } from "@/lib/types";

export interface StreamLog {
  role: AgentRole;
  level: string;
  message: string;
  ts: string;
}

export interface StreamState {
  connected: boolean;
  projectStatus?: ProjectStatus;
  projectProgress: number;
  agentStatus: Partial<Record<AgentRole, { status: AgentStatus; progress: number }>>;
  logs: StreamLog[];
  files: { path: string; language: string; bytes: number }[];
  completed: boolean;
}

const INITIAL: StreamState = {
  connected: false,
  projectProgress: 0,
  agentStatus: {},
  logs: [],
  files: [],
  completed: false,
};

/**
 * Subscribes to the project's WebSocket and reduces events into render state.
 * Auto-reconnects with backoff. Pass `enabled=false` to pause.
 */
export function useProjectStream(projectId: string | null, enabled = true) {
  const [state, setState] = useState<StreamState>(INITIAL);
  const wsRef = useRef<WebSocket | null>(null);
  const retryRef = useRef(0);

  useEffect(() => {
    if (!projectId || !enabled) return;
    let closed = false;

    function connect() {
      const ws = new WebSocket(projectSocketUrl(projectId!));
      wsRef.current = ws;

      ws.onopen = () => {
        retryRef.current = 0;
        setState((s) => ({ ...s, connected: true }));
      };

      ws.onmessage = (event) => {
        const data = JSON.parse(event.data);
        setState((s) => reduce(s, data));
      };

      ws.onclose = () => {
        setState((s) => ({ ...s, connected: false }));
        if (closed) return;
        const delay = Math.min(1000 * 2 ** retryRef.current, 10000);
        retryRef.current += 1;
        setTimeout(connect, delay);
      };

      ws.onerror = () => ws.close();
    }

    connect();
    return () => {
      closed = true;
      wsRef.current?.close();
    };
  }, [projectId, enabled]);

  return state;
}

function reduce(state: StreamState, ev: any): StreamState {
  switch (ev.type) {
    case "project.status":
      return {
        ...state,
        projectStatus: ev.status,
        projectProgress: ev.progress ?? state.projectProgress,
      };
    case "project.completed":
      return { ...state, completed: true, projectProgress: 100 };
    case "agent.status":
      return {
        ...state,
        agentStatus: {
          ...state.agentStatus,
          [ev.role]: { status: ev.status, progress: ev.progress },
        },
      };
    case "agent.log":
      return {
        ...state,
        logs: [
          ...state.logs.slice(-200),
          { role: ev.role, level: ev.log.level, message: ev.log.message, ts: ev.log.ts },
        ],
      };
    case "file.created":
      return { ...state, files: [...state.files, ev.file] };
    default:
      return state;
  }
}

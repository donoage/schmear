import { homedir } from "node:os";
import { join } from "node:path";
import { workerEnv } from "../acp.ts";
import type { AgentAdapter, AgentPool, AgentReading, Lane, LaunchSpec, WorkerFailure } from "../types.ts";
import {
  DETECT_TIMEOUT_MS,
  errorMessage,
  execFileAsync,
  firstLine,
  unreadable,
  versionLine,
} from "../util.ts";

const STATUS_TIMEOUT_MS = 10_000;
const QUOTA_RE =
  /usage limit|rate limit|quota exceeded|out of (credits|usage)|billing|spend limit|too many requests|upgrade your plan/i;
const FAIL_REPLY_RE =
  /^\s*(Upgrade your plan to continue|You(?:'ve| have) reached your (?:usage|spend) limit.*)\s*$/i;

/** `~/.cursor`. */
export const cursorConfigDir = (env?: Record<string, string>): string =>
  join(env?.HOME || process.env.HOME || homedir(), ".cursor");

export function parseCursorStatus(stdout: string): { email?: string; plan?: string } | undefined {
  const emailMatch = /Logged in as\s+(\S+)/i.exec(stdout);
  if (!emailMatch) return undefined;
  const teamMatch = /Team:\s+([^\n(]+)/i.exec(stdout);
  const email = emailMatch[1];
  const plan = teamMatch ? `Team: ${teamMatch[1].trim()}` : undefined;
  return { email, ...(plan ? { plan } : {}) };
}

export async function readCursorUsage(bin: string, env?: Record<string, string>): Promise<AgentReading> {
  const fetchedAt = Date.now();
  try {
    const { stdout } = await execFileAsync(bin, ["status"], {
      env: workerEnv(env),
      timeout: STATUS_TIMEOUT_MS,
    });
    const status = parseCursorStatus(stdout);
    if (!status) {
      return unreadable("cursor", "cursor-agent is not signed in (run `cursor-agent login`)", [], fetchedAt);
    }
    const pool: AgentPool = {
      id: "cursor",
      agent: "cursor",
      keys: ["cursor"],
      windows: [{ kind: "period", remaining: 1, resetsAt: null, periodHours: 168 }],
      unmetered: true,
    };
    return { agent: "cursor", fetchedAt, pools: [pool], warnings: [], source: "unmetered" };
  } catch (err) {
    const e = err as { stdout?: string; stderr?: string };
    const line = firstLine(e.stdout ?? "") || firstLine(e.stderr ?? "") || errorMessage(err);
    return unreadable("cursor", `cursor-agent status failed: ${line}`, [], fetchedAt);
  }
}

export const cursorAdapter: AgentAdapter = {
  id: "cursor",

  isClient(clientName: string): boolean {
    return /cursor/i.test(clientName);
  },

  async find(
    bin: string,
    env?: Record<string, string>,
  ): Promise<{ version: string; plan?: string; email?: string } | { error: string }> {
    try {
      const version = await versionLine(bin, workerEnv(env));
      const { stdout } = await execFileAsync(bin, ["status"], {
        env: workerEnv(env),
        timeout: DETECT_TIMEOUT_MS,
      });
      const status = parseCursorStatus(stdout);
      if (!status) {
        return { error: "cursor-agent is not signed in (run `cursor-agent login`)" };
      }
      return { version, ...status };
    } catch (err) {
      return { error: errorMessage(err) };
    }
  },

  readUsage(bin: string, env?: Record<string, string>): Promise<AgentReading> {
    return readCursorUsage(bin, env);
  },

  async launch(lane: Lane, _cwd: string, bin: string, env?: Record<string, string>): Promise<LaunchSpec> {
    return {
      command: bin,
      args: ["acp"],
      env: workerEnv(env),
      // cursor-agent ACP encodes effort inside the model id (e.g. `claude-opus-5-5[context=300k,effort=medium,fast=false]`)
      // and has no separate `thought_level` config option.
      config: { mode: "agent", model: lane.model },
      failReply: FAIL_REPLY_RE,
    };
  },

  classifyFailure(f: WorkerFailure): "quota" | "failed" {
    return QUOTA_RE.test(f.message) ? "quota" : "failed";
  },
};

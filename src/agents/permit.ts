import type { RequestPermissionRequest, RequestPermissionResponse } from "@agentclientprotocol/sdk";
import type { Ask } from "../types.ts";
import { errorMessage, isRecord, truncate } from "../util.ts";

function namedPaths(req: RequestPermissionRequest): string[] {
  const paths = (req.toolCall.locations ?? []).map((l) => l.path);
  for (const c of req.toolCall.content ?? []) {
    if (c.type === "diff") {
      paths.push(c.path);
    }
  }
  return [...new Set(paths)];
}

const MAX_DETAIL_CHARS = 1500;
const MAX_LABEL_CHARS = 300;

/** Control, bidi and other invisible characters as `\u{…}`, so a worker cannot hide or restyle what the user approves. */
const visible = (text: string): string =>
  text.replace(/[\p{C}\p{Zl}\p{Zp}]/gu, (c) => `\\u{${(c.codePointAt(0) as number).toString(16)}}`);

/** What the call would do: its raw input, else the text and new file contents it shows. */
function detail(req: RequestPermissionRequest): string {
  const { rawInput, content } = req.toolCall;
  const shown =
    rawInput !== undefined && rawInput !== null
      ? rawInput
      : (content ?? []).flatMap((c): unknown[] =>
          c.type === "diff"
            ? [{ path: c.path, newText: c.newText }]
            : c.type === "content" && c.content.type === "text"
              ? [c.content.text]
              : [],
        );
  const text = isRecord(shown) || Array.isArray(shown) ? JSON.stringify(shown) : String(shown);
  return text === "[]" || text === "{}" ? "" : `\n${truncate(visible(text), MAX_DETAIL_CHARS)}`;
}

const CANCELLED: RequestPermissionResponse = { outcome: { outcome: "cancelled" } };

function rejection(req: RequestPermissionRequest): RequestPermissionResponse {
  const reject = req.options.filter((o) => o.kind === "reject_once");
  const option = reject.find((o) => o.optionId === "decline") ?? reject[0];
  return option ? { outcome: { outcome: "selected", optionId: option.optionId } } : CANCELLED;
}

const MAX_NOTE_TITLE_CHARS = 120;
const MAX_NOTE_PATHS = 3;

function compactNoteText(
  raw: string | null | undefined,
  fallback: string,
  max = MAX_NOTE_TITLE_CHARS,
): string {
  const singleLine = visible((raw ?? "").replace(/[\r\n]+/g, " ").trim());
  if (!singleLine) return fallback;
  return singleLine.length > max ? `${singleLine.slice(0, max - 1)}…` : singleLine;
}

function notePaths(paths: string[]): string {
  if (paths.length === 0) return "";
  const shown = paths.slice(0, MAX_NOTE_PATHS).map((p) => compactNoteText(p, p, MAX_NOTE_TITLE_CHARS));
  const extra = paths.length - shown.length;
  return `: ${shown.join(", ")}${extra > 0 ? ` (+${extra} more)` : ""}`;
}

export async function permit(
  req: RequestPermissionRequest,
  turn: AbortSignal,
  ctx: { who: string; ask?: Ask; note(text: string): void },
): Promise<RequestPermissionResponse> {
  const { kind, title } = req.toolCall;
  const paths = namedPaths(req);
  let answer: RequestPermissionResponse;

  if (!ctx.ask) {
    if (!turn.aborted) {
      const noteTitle = compactNoteText(title, "a tool call");
      const noteKind = compactNoteText(kind, "other", 40);
      ctx.note(`permission declined (no interactive prompt): ${noteTitle} (${noteKind}${notePaths(paths)})`);
    }
    answer = rejection(req);
  } else {
    const label = (text: string) => truncate(visible(text), MAX_LABEL_CHARS);
    const where = paths.length > 0 ? `: ${label(paths.join(", "))}` : "";
    const message = `${ctx.who} asks: ${label(title ?? "a tool call")} (${kind ?? "other"}${where})${detail(req)}`;
    try {
      const optionId = await ctx.ask(message, req.options, turn);
      answer = optionId === undefined ? rejection(req) : { outcome: { outcome: "selected", optionId } };
    } catch (err) {
      if (!turn.aborted) {
        ctx.note(`permission prompt failed: ${errorMessage(err)}; rejected`);
      }
      answer = rejection(req);
    }
  }
  return turn.aborted ? CANCELLED : answer;
}

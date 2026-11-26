"""Export the Claude Code session that built this project into reviewable files.

    python3 context/export_conversation.py <session.jsonl>

Writes:
  context/conversation/transcript.md        every user message and assistant reply, in order,
                                             with tool calls as one-line summaries (no tool output)
  context/conversation/user_requests.md     just the user's messages, numbered (the requirements trail)
  context/conversation/session_stripped.jsonl.gz
                                             the raw log with images removed and long tool outputs
                                             truncated to 2 kB, for agents that want full detail
"""
import gzip, json, re, sys
from pathlib import Path

SRC = Path(sys.argv[1])
OUT = Path(__file__).resolve().parent / "conversation"
OUT.mkdir(parents=True, exist_ok=True)
NOISE = ("<system-reminder>", "<task-notification>", "<local-command", "[SYSTEM NOTIFICATION")


def clean_user_text(t):
    t = re.sub(r"<system-reminder>.*?</system-reminder>", "", t, flags=re.S)
    t = re.sub(r"<task-notification>.*?</task-notification>", "", t, flags=re.S)
    t = re.sub(r"\[SYSTEM NOTIFICATION.*?(?=\n\n|$)", "", t, flags=re.S)
    return t.strip()


def tool_line(b):
    name, inp = b.get("name", "?"), b.get("input", {}) or {}
    desc = inp.get("description") or inp.get("file_path") or inp.get("url") or inp.get("query") or inp.get("prompt", "")
    return f"- `{name}`: {str(desc).strip().splitlines()[0][:160] if desc else ''}"


md, req = ["# Floaty: full working session with Claude Code\n",
           "Exported from the Claude Code session log. Tool calls are listed one per line; their outputs are omitted "
           "(see `session_stripped.jsonl.gz` for them). Assistant reasoning is not included.\n"], ["# User requests, in order\n"]
n_user = 0
stripped = gzip.open(OUT / "session_stripped.jsonl.gz", "wt", encoding="utf8")
for line in SRC.open(encoding="utf8"):
    try:
        d = json.loads(line)
    except json.JSONDecodeError:
        continue
    msg = d.get("message") or {}
    content = msg.get("content")
    # stripped raw copy
    if isinstance(content, list):
        for b in content:
            if b.get("type") == "image":
                b["source"] = {"omitted": "image"}
            if b.get("type") == "thinking":
                b["thinking"] = "[omitted]"
                b.pop("signature", None)
            if b.get("type") == "tool_result":
                c = b.get("content")
                if isinstance(c, list):
                    for cc in c:
                        if cc.get("type") == "image":
                            cc["source"] = {"omitted": "image"}
                        if cc.get("type") == "text" and len(cc.get("text", "")) > 2000:
                            cc["text"] = cc["text"][:2000] + " …[truncated]"
                elif isinstance(c, str) and len(c) > 2000:
                    b["content"] = c[:2000] + " …[truncated]"
    stripped.write(json.dumps(d, ensure_ascii=False) + "\n")
    # readable transcript
    role = d.get("type")
    if role == "user":
        texts = [content] if isinstance(content, str) else [b.get("text", "") for b in (content or []) if b.get("type") == "text"]
        t = clean_user_text("\n".join(x for x in texts if x))
        if t and not t.startswith(("Tool loaded", "[Request interrupted")) and not any(t.startswith(nz) for nz in NOISE):
            n_user += 1
            md.append(f"\n---\n\n## User ({n_user})\n\n{t}\n")
            req.append(f"{n_user}. {t}\n")
    elif role == "assistant" and isinstance(content, list):
        parts = []
        for b in content:
            if b.get("type") == "text" and b.get("text", "").strip():
                parts.append(b["text"].strip())
            elif b.get("type") == "tool_use":
                parts.append(tool_line(b))
        if parts:
            md.append("\n**Claude:**\n\n" + "\n\n".join(parts) + "\n")
stripped.close()
(OUT / "transcript.md").write_text("\n".join(md), encoding="utf8")
(OUT / "user_requests.md").write_text("\n".join(req), encoding="utf8")
print(n_user, "user messages;", sum(f.stat().st_size for f in OUT.iterdir()) // 1_000_000, "MB written to", OUT)

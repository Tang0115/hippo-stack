#!/usr/bin/env bash
# hippostack PreToolUse hook (Bash): inside a hippostack project, make Claude ask the owner before any
# push, PR, merge, publish or deploy, even if an agent ignores the written rules.
# Silent everywhere else.
input="$(cat)"
/usr/bin/python3 - "$input" <<'PY'
import json, os, re, shlex, sys

try:
    data = json.loads(sys.argv[1])
except Exception:
    sys.exit(0)
cmd = (data.get("tool_input") or {}).get("command") or ""
cwd = data.get("cwd") or os.getcwd()

def in_hippostack(path):
    if "/.hippostack-worktrees/" in path + "/":
        return True
    p = os.path.abspath(path)
    while True:
        if os.path.isdir(os.path.join(p, ".hippostack")):
            return True
        parent = os.path.dirname(p)
        if parent == p:
            return False
        p = parent

if not in_hippostack(cwd):
    sys.exit(0)

# Look at real command words only, not text inside quotes (echo "git push later" is fine).
try:
    lexer = shlex.shlex(cmd, posix=True, punctuation_chars=";&|()")
    lexer.whitespace_split = True
    tokens = list(lexer)
except ValueError:
    tokens = cmd.split()

segments, cur = [], []
for t in tokens:
    if t and set(t) <= set(";&|()"):
        segments.append(cur); cur = []
    else:
        cur.append(t)
segments.append(cur)

def words(seg):
    # drop leading env assignments and wrappers
    i = 0
    while i < len(seg) and (re.match(r"^\w+=", seg[i]) or seg[i] in ("npx", "sudo", "command", "env")):
        i += 1
    return seg[i:]

def git_sub(w):
    i = 1
    while i < len(w) and w[i].startswith("-"):
        i += 2 if w[i] in ("-C", "-c") else 1
    return w[i] if i < len(w) else ""

hit = None
for seg in segments:
    w = words(seg)
    if not w:
        continue
    tool = os.path.basename(w[0])
    rest = w[1:]
    if tool == "git" and git_sub(w) in ("push", "merge"):
        hit = f"git {git_sub(w)}"
    elif tool == "gh" and rest[:1] == ["pr"] and rest[1:2] and rest[1] in ("create", "merge"):
        hit = f"gh pr {rest[1]}"
    elif tool in ("npm", "pnpm", "yarn") and "publish" in rest:
        hit = f"{tool} publish"
    elif tool in ("vercel", "netlify", "fly", "flyctl", "firebase", "wrangler", "railway", "heroku", "eas") and (
        tool == "vercel" or any(x in rest for x in ("deploy", "publish", "up", "submit"))
    ):
        hit = f"{tool} deploy"
    if hit:
        break

if hit:
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": f"hippostack: '{hit}' ships work. The owner approves this every time.",
        }
    }, indent=1))
PY
exit 0

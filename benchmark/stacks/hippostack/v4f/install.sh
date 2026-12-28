#!/usr/bin/env bash
# Install tstack into Claude Code by symlinking (edits in this repo apply immediately).
#   ./install.sh              link ~/.claude/tstack and ~/.claude/skills/tstack*
#   ./install.sh --hooks      also add tstack's hooks to ~/.claude/settings.json (backup kept)
#   ./install.sh --uninstall  remove only tstack's links and hooks
set -euo pipefail

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
claude="$HOME/.claude"
skills_dir="$claude/skills"
targets=("$claude/tstack:$repo")
# The `tstack` launcher (starts on Haiku), only where ~/.local/bin already exists.
[[ -d "$HOME/.local/bin" ]] && targets+=("$HOME/.local/bin/tstack:$repo/bin/tstack")
for d in "$repo"/skills/*/; do
  name="$(basename "$d")"
  targets+=("$skills_dir/$name:$repo/skills/$name")
done

points_into_repo() { [[ -L "$1" && "$(readlink "$1")" == "$repo"* ]]; }

# Add (mode=add) or remove (mode=remove) tstack hooks, marked with _tstack_source.
settings_hooks() {
  local settings="$claude/settings.json"
  [[ "$1" == "remove" && ! -f "$settings" ]] && return 0
  /usr/bin/python3 - "$1" "$settings" <<'PY'
import json, os, shutil, sys
mode, path = sys.argv[1], sys.argv[2]
data = json.load(open(path)) if os.path.exists(path) else {}
hooks = data.setdefault("hooks", {})
for event in list(hooks):
    hooks[event] = [h for h in hooks[event] if not (isinstance(h, dict) and h.get("_tstack_source"))]
if mode == "add":
    hooks.setdefault("Stop", []).append({
        "hooks": [{"type": "command", "command": "bash ~/.claude/tstack/hooks/end-of-job.sh", "timeout": 10}],
        "_tstack_source": "end-of-job",
    })
    hooks.setdefault("UserPromptSubmit", []).append({
        "hooks": [{"type": "command", "command": "bash ~/.claude/tstack/hooks/start-job.sh", "timeout": 10}],
        "_tstack_source": "start-job",
    })
    hooks.setdefault("PreToolUse", []).append({
        "matcher": "Bash",
        "hooks": [{"type": "command", "command": "bash ~/.claude/tstack/hooks/ask-before-ship.sh", "timeout": 10}],
        "_tstack_source": "ask-before-ship",
    })
for event in [e for e, v in hooks.items() if not v]:
    del hooks[event]

# Hide overlapping gstack/pstack skills from automatic use (still typeable as /name).
OVERLAPS = ["qa", "qa-only", "review", "gstack-ship", "ship", "land-and-deploy", "gstack",
            "_gstack-command", "pstack:poteto-mode"]
record = os.path.join(os.path.dirname(path), ".tstack-overrides.json")
overrides = data.setdefault("skillOverrides", {})
added = json.load(open(record)) if os.path.exists(record) else []
for k in added:
    if overrides.get(k) == "user-invocable-only":
        del overrides[k]
added = []
if mode == "add":
    for k in OVERLAPS:
        if k not in overrides:
            overrides[k] = "user-invocable-only"
            added.append(k)
if added:
    json.dump(added, open(record, "w"))
elif os.path.exists(record):
    os.remove(record)
if not overrides:
    del data["skillOverrides"]
if os.path.exists(path):
    shutil.copy(path, path + ".tstack-bak")
os.makedirs(os.path.dirname(path), exist_ok=True)
with open(path + ".tmp", "w") as f:
    json.dump(data, f, indent=2)
    f.write("\n")
os.replace(path + ".tmp", path)
PY
}

if [[ "${1:-}" == "--uninstall" ]]; then
  for t in "${targets[@]}"; do
    link="${t%%:*}"
    if points_into_repo "$link"; then rm "$link"; echo "removed $link"; fi
  done
  settings_hooks remove && echo "removed tstack hooks from $claude/settings.json (if any)"
  exit 0
fi

# Check every target before changing anything, so a clash leaves the system untouched.
for t in "${targets[@]}"; do
  link="${t%%:*}"
  if [[ -e "$link" || -L "$link" ]] && ! points_into_repo "$link"; then
    echo "tstack: $link already exists and is not a tstack link; not touching it." >&2
    exit 1
  fi
done

mkdir -p "$skills_dir"
for t in "${targets[@]}"; do
  link="${t%%:*}"; src="${t#*:}"
  ln -sfn "$src" "$link"
done
if [[ "${1:-}" == "--hooks" ]]; then
  settings_hooks add
  echo "tstack hooks added to $claude/settings.json (backup: settings.json.tstack-bak)"
fi
echo "tstack installed: ${#targets[@]} links. Start with: tstack   (or /tstack in any Claude Code session)"

#!/usr/bin/env bash
# hippostack Stop hook: once a job's report is written, don't let the session stop until the
# project notebook has the job and hippostack's friction log was written (improve/ step).
# Silent (allows stop) outside hippostack projects, mid-job, and on a repeated stop.
input="$(cat)"
field() { printf '%s' "$input" | /usr/bin/python3 -c "import json,sys;d=json.load(sys.stdin);v=d.get('$1');print('' if v is None else v)" 2>/dev/null; }

[[ "$(field stop_hook_active)" == "True" ]] && exit 0
cwd="$(field cwd)"; cwd="${cwd:-$PWD}"
marker="$cwd/.hippostack/active-job"
[[ -f "$marker" ]] || exit 0
job="$(sed -n 1p "$marker" | tr -d '[:space:]')"
start="$(sed -n 2p "$marker" | tr -d '[:space:]')"
[[ -n "$job" ]] || exit 0
ev="$cwd/.hippostack/evidence/$job"
# A reviewer is still reading (solo.md step 5): let the turn end so its answer can arrive.
[[ -n "$(find "$ev/review.pending" -mmin -20 2>/dev/null)" ]] && exit 0   # stale after 20 min
missing=()

# Files changed since the job opened (ignoring .hippostack)? Then proof and a report are required.
changed=no
# The work may sit in a separate work copy the project's rules asked for (path in $ev/work-copy).
dirs=("$cwd"); [[ -f "$ev/work-copy" ]] && copy="$(sed -n 1p "$ev/work-copy" | tr -d '\n')" && [[ -d "$copy" ]] && dirs+=("$copy")
for d in "${dirs[@]}"; do
  if [[ -n "$start" && "$start" != none ]] && git -C "$d" rev-parse --git-dir >/dev/null 2>&1; then
    if ! git -C "$d" diff --quiet "$start" -- . ':!.hippostack' ':!.gitignore' ':!node_modules' 2>/dev/null \
       || [[ -n "$(git -C "$d" ls-files --others --exclude-standard -- . ':!.hippostack' ':!.gitignore' ':!node_modules' 2>/dev/null)" ]]; then
      changed=yes
    fi
  fi
done
if [[ "$changed" == yes ]]; then
  [[ -n "$(find "$ev" -name results.json 2>/dev/null | head -n1)" ]] || missing+=("prove the change: project tests via drivers/suite-results.mjs or a journey, saving results.json under $ev (see ~/.claude/hippostack/shared/solo.md step 5)")
  [[ -f "$ev/report.md" ]] || missing+=("write the owner report to $ev/report.md and pass ~/.claude/hippostack/drivers/report-check.mjs")
fi
[[ -f "$ev/report.md" ]] || { [[ ${#missing[@]} -eq 0 ]] && exit 0; }

[[ -f "$ev/report.md" ]] && ! grep -q "$job" "$cwd/.hippostack/notebook.md" 2>/dev/null && missing+=("add job $job to .hippostack/notebook.md (hippostack-notebook update)")
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
if [[ -f "$ev/report.md" ]] && command -v node >/dev/null && ! rc="$(node "$here/../drivers/report-check.mjs" "$ev/report.md" 2>&1)"; then
  missing+=("fix the owner report ($ev/report.md): $(printf '%s' "$rc" | tail -n +2 | tr '\n' ' ')")
fi
[[ ! -f "$ev/report.md" || -f "$ev/friction.done" ]] || missing+=("log hippostack friction for $job to ~/.claude/hippostack/improve/inbox.md, then touch $ev/friction.done (hippostack-improve)")
[[ ${#missing[@]} -eq 0 ]] && exit 0

reason="hippostack end-of-job: $(IFS='; '; echo "${missing[*]}"). When that's done, make your final message the owner report itself: paste the full contents of $ev/report.md, and nothing about these checks."
/usr/bin/python3 -c 'import json,sys;print(json.dumps({"decision":"block","reason":sys.argv[1]}))' "$reason"
exit 0

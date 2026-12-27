#!/usr/bin/env bash
# hippostack UserPromptSubmit hook: a prompt starting with "/hippostack " opens a job mechanically, so
# even a model that skims the instructions has a job folder and an open job the end-of-job hook
# will hold it to. Other prompts, and an already-open job, are left alone.
input="$(cat)"
read_field() { printf '%s' "$input" | /usr/bin/python3 -c "import json,sys;d=json.load(sys.stdin);print(d.get('$1') or '')" 2>/dev/null; }
prompt="$(read_field prompt)"
[[ "$prompt" =~ ^[[:space:]]*/hippostack([[:space:]]|$) ]] || exit 0
cwd="$(read_field cwd)"; cwd="${cwd:-$PWD}"
[[ -f "$cwd/.hippostack/active-job" ]] && exit 0

slug="$(printf '%s' "${prompt#*/hippostack}" | tr '[:upper:]' '[:lower:]' | tr -cs 'a-z0-9' '-' | sed 's/^-//' | cut -d- -f1-4 | cut -c1-30 | sed 's/-$//')"
id="$(date +%Y%m%d-%H%M)-${slug:-job}"
commit="$(git -C "$cwd" rev-parse --verify -q HEAD 2>/dev/null)" || commit=none
ev="$cwd/.hippostack/evidence/$id"
mkdir -p "$ev"
printf '%s\n%s\n' "$id" "$commit" > "$cwd/.hippostack/active-job"
# Keep job files out of commits through git's own private list, so the project's .gitignore isn't
# edited. No git yet: write .gitignore, so a later "git init" can't pick up the secrets file.
if exclude="$(cd "$cwd" && git rev-parse --git-path info/exclude 2>/dev/null)"; then
  [[ "$exclude" = /* ]] || exclude="$cwd/$exclude"
  mkdir -p "$(dirname "$exclude")"; pre='**/'
else
  exclude="$cwd/.gitignore"; pre=''
fi
touch "$exclude"
[[ -s "$exclude" && -n "$(tail -c1 "$exclude")" ]] && echo >> "$exclude"
for line in .hippostack/evidence/ .hippostack/secrets.md .hippostack/active-job; do
  grep -qxF "$pre$line" "$exclude" || echo "$pre$line" >> "$exclude"
done
# Personal list of projects that use hippostack: kept out of the repo (it holds local paths).
list="${HIPPOSTACK_PROJECTS:-$HOME/.claude/hippostack-projects.txt}"
touch "$list" && { grep -qxF "$cwd" "$list" || echo "$cwd" >> "$list"; }

msg="hippostack job $id is open. Evidence folder: $ev. If you change files, the session can't end until that folder has: a results.json (the project's own tests via ~/.claude/hippostack/drivers/suite-results.mjs; a browser journey per ~/.claude/hippostack/shared/journeys.md only for screen changes tests can't see) and report.md that passes node ~/.claude/hippostack/drivers/report-check.mjs. Up to about 30 files, risky or not? Follow ~/.claude/hippostack/shared/solo.md (one page) and nothing else."
/usr/bin/python3 -c 'import json,sys;print(json.dumps({"hookSpecificOutput":{"hookEventName":"UserPromptSubmit","additionalContext":sys.argv[1]}}))' "$msg"
exit 0

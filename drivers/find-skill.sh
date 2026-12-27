#!/usr/bin/env bash
# Print the path of an outside specialist's instructions, so hippostack can follow them even after
# gstack or pstack update (pstack lives in a versioned folder).
#   find-skill.sh gstack <skill>            ~/.claude/skills/gstack/<skill>/SKILL.md
#   find-skill.sh gstack <path/to/file.md>  a file inside gstack
#   find-skill.sh pstack <skill>            newest pstack version: skills/<skill>/SKILL.md
#   find-skill.sh pstack playbook:<name>    newest pstack version: poteto-mode playbook
# Exit 1 with "MISSING <pack> <name>" when it isn't installed.
pack="${1:-}"; name="${2:-}"
case "$pack" in
  gstack)
    base="$HOME/.claude/skills/gstack"
    if [[ "$name" == *.md ]]; then path="$base/$name"; else path="$base/$name/SKILL.md"; fi ;;
  pstack)
    root="$HOME/.claude/plugins/cache/cursor-plugins/pstack"
    version="$(ls "$root" 2>/dev/null | sort -V | tail -n1)"
    base="$root/$version"
    if [[ "$name" == playbook:* ]]; then path="$base/skills/poteto-mode/playbooks/${name#playbook:}.md"
    elif [[ "$name" == *.md ]]; then path="$base/$name"
    else path="$base/skills/$name/SKILL.md"; fi ;;
  *) echo "usage: find-skill.sh gstack|pstack <name>"; exit 2 ;;
esac
if [[ -n "$name" && -f "$path" ]]; then echo "$path"; else echo "MISSING $pack $name"; exit 1; fi

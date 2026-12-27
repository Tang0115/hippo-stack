#!/usr/bin/env bash
# Update hippostack from GitHub, keeping local self-improvements, then reinstall and test.
set -euo pipefail
repo="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
cd "$repo"
if [[ -n "$(git status --porcelain)" ]]; then
  echo "UPGRADE: stopped. hippostack has uncommitted changes; commit or discard them first."; exit 1
fi
before="$(git rev-parse HEAD)"
git fetch --quiet origin
if ! git rebase --quiet origin/main; then
  git rebase --abort || true
  echo "UPGRADE: stopped. Local improvements conflict with GitHub; nothing changed."; exit 1
fi
echo "New since last time:"; git log --oneline "$before..HEAD" | grep -v "^$" || echo "  (nothing new)"
npm install --silent
./install.sh --hooks >/dev/null
if npm test >/dev/null 2>&1; then echo "UPGRADE: ok"; else echo "UPGRADE: tests failed (run 'npm test' in $repo)"; exit 1; fi

#!/usr/bin/env bash
# First-time hippostack setup on a computer: dependencies, browser, links, guard rails, tests.
set -euo pipefail
repo="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
cd "$repo"
command -v node >/dev/null || { echo "hippostack needs Node.js (https://nodejs.org)"; exit 1; }
npm install --silent
npx playwright install chromium
./install.sh --hooks
npm test >/dev/null 2>&1 && echo "SETUP: ok. Start Claude Code on Opus and type /hippostack" || { echo "SETUP: tests failed; run 'npm test' in $repo to see why"; exit 1; }

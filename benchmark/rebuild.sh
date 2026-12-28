#!/usr/bin/env bash
# Free offline rebuild: charts, tables and NUMBERS.md from the published run-level data in benchmark/data.
# No network, no model calls, no Docker. Needs Python 3 with matplotlib and scipy (see requirements.txt).
# Steps that need the unpublished raw result rows or run folders are listed in benchmark/README.md, not run here.
set -euo pipefail
cd "$(dirname "$0")/analysis"
STATUS='final, Dec 27, corrected grades; Haiku priced per request'
python3 -I charts.py ..                 # c4, c5, c9, c10 charts + charts/data/*.csv
python3 -I native_charts.py ..          # c13 charts (four-hour as-designed round)
python3 -I diagrams.py ..               # c2 how-it-works diagrams (first round only)
python3 -I dsl_counterfactuals.py ..    # c6 chart + derived/dsl_regrade_b_effect.md (diagnostic only)
python3 -I diagnostic_exclusions.py ..  # derived/diagnostic_exclusions.md (diagnostic only)
python3 -I capability.py .. "$STATUS"   # c12 charts, data/capability_*.{csv,json}, derived/capability_tables.md
python3 -I make_numbers.py .. "$STATUS" # NUMBERS.md
python3 -I stage_table.py ../data/native_stages.jsonl ../data/runs_native.csv > ../derived/native_stages.md
echo "rebuild done"

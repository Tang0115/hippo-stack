#!/bin/bash
# Diagnostic regrade A (Dec 26): grader load artefact check on an idle PC. Copies run.json + model.patch only (never container.env)
# into /root/swebp/diag-regrade/A/<run>, grades one at a time with the unchanged grader, logs reward and grade time.
S=/root/swebp; D=$S/diag-regrade/A; mkdir -p $D; L=$D/log.tsv
runs="$(ls -d $S/runs56/flipt-524f2773-* 2>/dev/null) $S/runs56/openlibrary-53d376b1-tstack-v4j $S/runs56/ansible-c1f2df47-tstack-v4g $S/runs56/element-web-772df302-tstack-haiku $S/rb-runs56/ktx-0.10.0-gstack"
for r in $runs; do [ -f $r/run.json ] && [ -f $r/model.patch ] || { echo -e "$(basename $r)\tSKIP-no-files" >> $L; continue; }
  n=$(basename $r); o=$D/$n; rm -rf $o; mkdir -p $o; cp $r/run.json $r/model.patch $o/
  case $r in */rb-runs56/*) H=$S/rb-bench56;; *) H=$S/bench56;; esac
  t0=$(date +%s); (cd $H && SWEBP_ROOT=$S /opt/node/bin/node bin/grade.mjs $o > $o/grade.out 2>&1); t1=$(date +%s)
  new=$(python3 -c "import json;print(json.load(open('$o/grade.json')).get('reward'))" 2>/dev/null); old=$(python3 -c "import json;g=json.load(open('$r/grade.json'));print(g.get('reward'),round((g.get('gradeMs') or 0)/6e4,1))" 2>/dev/null)
  echo -e "$n\tofficial=$old\tregrade=$new\tregrade_min=$(( (t1-t0)/60 ))\tload=$(cut -d' ' -f1 /proc/loadavg)" >> $L
done
echo DIAG-A-DONE >> $L

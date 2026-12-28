#!/bin/bash
# Idle regrade of native ("as designed") failures (Dec 27), same rule as regrades F/F2: every failed or partial
# native grade regraded on the idle PC with the unchanged grader; a second pass on those that differ.
# Usage: regradeN.sh <pass name, e.g. N1> <list file of vm/<bench>/<run> dirs under $N>. Official grades are never touched.
S=/root/swebp; N=$S/diag-regrade/N; P=$1; L=$N/$P.tsv; mkdir -p $N/out-$P
job() { src=$1; n=$(basename $src); b=$(basename $(dirname $src)); o=$N/out-$P/$n; rm -rf $o; mkdir -p $o
  cp $src/run.json $src/model.patch $o/ 2>/dev/null || { echo -e "vm\t$b/$n\tSKIP" >> $L; return; }
  case $b in rb-runs56*) H=$S/rb-bench56; E="SWEBP_TASKS=$S/rb-data SWEBP_IDS=$S/rb-ids-final.txt";; *) H=$S/bench56; E="";; esac
  t0=$(date +%s); (cd $H && env SWEBP_ROOT=$S $E /opt/node/bin/node bin/grade.mjs $o > $o/grade.out 2>&1); t1=$(date +%s)
  new=$(python3 -c "import json;print(json.load(open('$o/grade.json')).get('reward'))" 2>/dev/null)
  echo -e "vm\t$b/$n\tregrade=$new\tmin=$(( (t1-t0)/60 ))\tload=$(cut -d' ' -f1 /proc/loadavg)" >> $L; }
export -f job; export S N P L
sed "s#^#$N/#" $2 | xargs -P 2 -L 1 bash -c 'job $0'
echo "DIAG-$P-DONE" >> $L

#!/bin/bash
# Diagnostic regrade F (Dec 26): every failed or partial grade (197) regraded on the idle PC with the unchanged grader,
# 2 at a time, to separate load-induced grading failures from real ones. Copies only run.json + model.patch.
# VM runs arrive as /root/swebp/diag-regrade/F/vm/<bench>/<run>/{run.json,model.patch}. Official grades are never touched.
S=/root/swebp; F=$S/diag-regrade/F; L=$F/log.tsv; mkdir -p $F/out
job() { src=$1; m=$2; n=$(basename $src); b=$(basename $(dirname $src)); o=$F/out/$m-$n; rm -rf $o; mkdir -p $o
  cp $src/run.json $src/model.patch $o/ 2>/dev/null || { echo -e "$m\t$b/$n\tSKIP" >> $L; return; }
  case $b in rb-runs56) H=$S/rb-bench56; E="SWEBP_TASKS=$S/rb-data SWEBP_IDS=$S/rb-ids-final.txt";; *) H=$S/bench56; E="";; esac
  t0=$(date +%s); (cd $H && env SWEBP_ROOT=$S $E /opt/node/bin/node bin/grade.mjs $o > $o/grade.out 2>&1); t1=$(date +%s)
  new=$(python3 -c "import json;print(json.load(open('$o/grade.json')).get('reward'))" 2>/dev/null)
  echo -e "$m\t$b/$n\tregrade=$new\tmin=$(( (t1-t0)/60 ))\tload=$(cut -d' ' -f1 /proc/loadavg)" >> $L; }
export -f job; export S F L
{ for r in $(cat $F/fails-pc.txt); do echo "$S/$r pc"; done; for r in $(cat $F/fails-vm.txt); do echo "$F/vm/$r vm"; done; } > $F/queue.txt
xargs -P 2 -L 1 bash -c 'job $0 $1' < $F/queue.txt
echo DIAG-F-DONE >> $L

#!/bin/bash
# Second idle regrade (corrected-grade rule): the 12 runs whose first idle regrade differed from the official grade; one at a time.
S=/root/swebp; F=$S/diag-regrade/F; G=$S/diag-regrade/F2; L=$G/log.tsv; mkdir -p $G/out
while IFS=$'\t' read -r m run; do [ -n "$run" ] || continue
  n=$(basename $run); b=$(dirname $run); [ $m = pc ] && src=$S/$run || src=$F/vm/$run
  o=$G/out/$m-$n; rm -rf $o; mkdir -p $o; cp $src/run.json $src/model.patch $o/
  case $b in rb-runs56) H=$S/rb-bench56; E="SWEBP_TASKS=$S/rb-data SWEBP_IDS=$S/rb-ids-final.txt";; *) H=$S/bench56; E="";; esac
  t0=$(date +%s); (cd $H && env SWEBP_ROOT=$S $E /opt/node/bin/node bin/grade.mjs $o > $o/grade.out 2>&1); t1=$(date +%s)
  new=$(python3 -c "import json;print(json.load(open('$o/grade.json')).get('reward'))" 2>/dev/null)
  echo -e "$m\t$run\tregrade2=$new\tmin=$(( (t1-t0)/60 ))\tload=$(cut -d' ' -f1 /proc/loadavg)" >> $L
done < $G/list.txt
echo DIAG-F2-DONE >> $L

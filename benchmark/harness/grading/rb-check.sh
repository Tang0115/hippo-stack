#!/bin/bash
# Grader sanity check for the RoadmapBench pick: gold patch should score ~1, empty patch ~0. No model calls.
cd /root/swebp/rb-bench
export SWEBP_ROOT=/root/swebp SWEBP_TASKS=/root/swebp/rb-data
for t in $(sed 's#.*/##' /root/swebp/rb-pick.txt); do
  for w in gold empty; do nice -n 10 node bin/grade.mjs --check "$t" $w 2>&1 | tail -1; done
done
echo RB-CHECK-DONE

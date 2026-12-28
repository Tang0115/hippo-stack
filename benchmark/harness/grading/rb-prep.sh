#!/bin/bash
# RoadmapBench prep on the PC (no model usage): download tasks, pick 20 (rule below), pull their images.
# Pick rule (fixed before any run): sort tasks by slug; take the first task of each repo in turn, then the second, ... until 20.
L=/root/swebp/rb-prep.log; exec >> $L 2>&1; echo "$(date) prep start"
cd /root/swebp
[ -x rb-venv/bin/hf ] || { python3 -m venv rb-venv && rb-venv/bin/pip -q install huggingface_hub; } || { echo "PREP-FAIL venv"; exit 1; }
rb-venv/bin/hf download UnipatAI/RoadmapBench --repo-type dataset --local-dir rb-data --exclude "*/environment/repo/*" --exclude "*/environment/repo/*" || { echo "PREP-FAIL download"; exit 1; }
T=$(find rb-data -name task.toml -printf '%h\n' | sort)
echo "tasks found: $(echo "$T" | wc -l)"
python3 - "$T" > rb-pick.txt <<'PY'
import sys,re,os,collections
dirs=sys.argv[1].split('\n'); by=collections.OrderedDict()
for d in dirs:
    t=open(d+'/task.toml').read()
    m=re.search(r'^\s*(?:repo|repository)\s*=\s*"([^"]+)"',t,re.M)
    repo=m.group(1) if m else os.path.basename(d).rsplit('-',1)[0].split('_')[0]
    by.setdefault(repo,[]).append(d)
pick=[];i=0
while len(pick)<20 and any(i<len(v) for v in by.values()):
    for v in by.values():
        if i<len(v) and len(pick)<20: pick.append(v[i])
    i+=1
print('\n'.join(pick))
PY
echo "picked $(wc -l < rb-pick.txt) tasks"; cat rb-pick.txt
: > rb-images.txt
while read d; do grep -oP '^\s*docker_image\s*=\s*"\K[^"]+' $d/task.toml >> rb-images.txt || echo "NO-IMAGE $d"; done < rb-pick.txt
echo "images: $(sort -u rb-images.txt | wc -l)"
sort -u rb-images.txt | while read img; do nice -n 10 docker pull -q "$img" >/dev/null 2>&1 && echo "ok $img" || echo "FAIL $img"; done
df -h / | tail -1
echo "$(date) RB-PREP-DONE"

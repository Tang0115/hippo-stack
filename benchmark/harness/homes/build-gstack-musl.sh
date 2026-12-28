#!/bin/bash
# Rebuild gstack's Alpine (musl) home: the Dec 19 build failed in gstack setup (perl missing), so no skill folders.
S=/root/swebp; cd $S/src
docker run --rm -e SUF=-musl-new -e P=linux-x64-musl -e LIBC=musl -v $S/src:/src:ro -v $S/homes:/out alpine:3.20 sh -c 'apk add -q --no-cache bash >/dev/null; exec bash -c "$0"' '
set -euo pipefail
apk add -q --no-cache git ca-certificates curl unzip xz python3 libgcc libstdc++ ripgrep perl >/dev/null
mkdir -p /opt/node /opt/claude/bin /opt/bun/bin && tar -xJf /src/node-$LIBC.tar.xz -C /opt/node --strip-components 1
cp /src/claude-$P /opt/claude/bin/claude && cp /src/bun-$P/bun /opt/bun/bin/bun
export HOME=/root PATH=/opt/node/bin:/opt/claude/bin:/opt/bun/bin:$PATH
git config --global --add safe.directory "*"
mkdir -p /root/.claude/skills && cp -R /src/gstack /root/.claude/skills/gstack && cd /root/.claude/skills/gstack && bash ./setup --host claude --no-prefix 2>&1 | tail -5
echo "skill dirs: $(ls /root/.claude/skills | wc -l)"; ls /root/.claude/skills | tr "\n" " "
tar -cf /out/gstack$SUF.tar -C / root' > $S/build-gstack-musl.log 2>&1
echo "exit $?" >> $S/build-gstack-musl.log; echo GSTACK-MUSL-BUILT >> $S/build-gstack-musl.log

#!/bin/bash
# Build every arm's Linux home on the PC (HOME=/root), glibc and Alpine, latest versions (Dec 19, 2026):
# Claude Code 2.1.353 (checksum-verified), node 22.23.3, bun 1.5.0, gstack ec10f546 (1.113.1.0),
# pstack 0.15.51 (cursor/plugins 37a77f76), tstack v4f-frozen (48cfd8e = main dce4cf2 minus README) as "tstack".
S=/root/swebp; cd $S/src
for LIBC in glibc musl; do
  if [ $LIBC = musl ]; then BASE=alpine:3.20; SUF=-musl; P=linux-x64-musl; else BASE=debian:bookworm-slim; SUF=; P=linux-x64; fi
  for ARM in runtime plain pstack gstack tstack; do
    echo "== $ARM $LIBC $(date +%T)"
    docker run --rm -e ARM=$ARM -e SUF=$SUF -e P=$P -e LIBC=$LIBC -v $S/src:/src:ro -v $S/homes:/out $BASE sh -c 'command -v apk >/dev/null && apk add -q --no-cache bash >/dev/null; exec bash -c "$0"' '
set -euo pipefail
if command -v apk >/dev/null; then apk add -q --no-cache git ca-certificates curl unzip xz python3 libgcc libstdc++ ripgrep >/dev/null;
else apt-get update -qq >/dev/null && apt-get install -y -qq git ca-certificates curl unzip xz-utils python3 >/dev/null 2>&1; fi
mkdir -p /opt/node /opt/claude/bin /opt/bun/bin && tar -xJf /src/node-$LIBC.tar.xz -C /opt/node --strip-components 1
cp /src/claude-$P /opt/claude/bin/claude && cp /src/bun-$P/bun /opt/bun/bin/bun
export HOME=/root PATH=/opt/node/bin:/opt/claude/bin:/opt/bun/bin:$PATH
git config --global --add safe.directory "*"
if [ "$ARM" = runtime ]; then claude --version; node -v; tar -cf /out/runtime$SUF.tar -C / opt/node opt/claude opt/bun; exit 0; fi
mkdir -p /root/.claude
case $ARM in
  tstack) cp -R /src/tstack-v4f /root/tstack && cd /root/tstack && git init -q && git add -A && git -c user.email=b@b -c user.name=b commit -qm snapshot && npm ci --silent --no-audit --no-fund && bash ./install.sh --hooks | tail -1 ;;
  gstack) mkdir -p /root/.claude/skills && cp -R /src/gstack /root/.claude/skills/gstack && cd /root/.claude/skills/gstack && (bash ./setup --host claude --no-prefix 2>&1 | tail -3 || true) ;;
  pstack) mkdir -p /root/plugins /root/.claude/rules && cp -R /src/plugins/pstack /root/plugins/pstack && cp /src/pstack-models.md /root/.claude/rules/pstack-models.md ;;
  plain) ;;
esac
tar -cf /out/$ARM$SUF.tar -C / root
' 2>&1 | grep -v debconf | tail -4
  done
done
ls -la $S/homes; echo BUILD-DONE

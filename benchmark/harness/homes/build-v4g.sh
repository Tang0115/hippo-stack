#!/bin/bash
# Build the tstack v4g home (f053635) on the PC, same recipe as build-homes-pc.sh's tstack arm.
S=/root/swebp; cd $S/src
for LIBC in glibc musl; do
  if [ $LIBC = musl ]; then BASE=alpine:3.20; SUF=-musl; P=linux-x64-musl; else BASE=debian:bookworm-slim; SUF=; P=linux-x64; fi
  echo "== tstack-v4g $LIBC $(date +%T)"
  docker run --rm -e SUF=$SUF -e P=$P -e LIBC=$LIBC -v $S/src:/src:ro -v $S/homes:/out $BASE sh -c 'command -v apk >/dev/null && apk add -q --no-cache bash >/dev/null; exec bash -c "$0"' '
set -euo pipefail
if command -v apk >/dev/null; then apk add -q --no-cache git ca-certificates curl unzip xz python3 libgcc libstdc++ ripgrep >/dev/null;
else apt-get update -qq >/dev/null && apt-get install -y -qq git ca-certificates curl unzip xz-utils python3 >/dev/null 2>&1; fi
mkdir -p /opt/node /opt/claude/bin /opt/bun/bin && tar -xJf /src/node-$LIBC.tar.xz -C /opt/node --strip-components 1
cp /src/claude-$P /opt/claude/bin/claude && cp /src/bun-$P/bun /opt/bun/bin/bun
export HOME=/root PATH=/opt/node/bin:/opt/claude/bin:/opt/bun/bin:$PATH
git config --global --add safe.directory "*"
mkdir -p /root/.claude
cp -R /src/tstack-v4g /root/tstack && cd /root/tstack && git init -q && git add -A && git -c user.email=b@b -c user.name=b commit -qm snapshot && npm ci --silent --no-audit --no-fund && bash ./install.sh --hooks | tail -1
tar -cf /out/tstack-v4g$SUF.tar -C / root
' 2>&1 | grep -v debconf | tail -4
done
ls -la $S/homes | grep tstack; echo BUILD-V4G-DONE

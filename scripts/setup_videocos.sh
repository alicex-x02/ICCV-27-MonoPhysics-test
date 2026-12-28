#!/bin/bash
set -euo pipefail
cd /workspace
mkdir -p third_party data/videocos_demo
rev=91e105d6c9637030207d31c249937960ebd35507
if [ ! -d third_party/VideoCoS ]; then
  env -i PATH=/usr/bin:/bin HOME=/nonexistent GIT_CONFIG_NOSYSTEM=1 GIT_TERMINAL_PROMPT=0 git clone https://github.com/Yui010206/VideoCoS-code.git third_party/VideoCoS
  git -C third_party/VideoCoS checkout --detach "$rev"
fi
cd third_party/VideoCoS
test "$(git rev-parse HEAD)" = "$rev" || { echo "Check out $rev in a clean clone first"; exit 1; }
if ! test -f demo/SHA256SUMS; then bash scripts/download_demo.sh --no-rooms; fi
sha256sum --quiet -c demo/SHA256SUMS
ln -sfnT "$PWD/demo" /workspace/data/videocos_demo/demo

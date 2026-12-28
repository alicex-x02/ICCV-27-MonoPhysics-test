#!/bin/bash
set -eu
cd /workspace
v=third_party/VideoPhysEdit
if [ ! -d "$v" ]; then
  env -i PATH=/usr/bin:/bin HOME=/nonexistent GIT_CONFIG_NOSYSTEM=1 GIT_TERMINAL_PROMPT=0 git clone https://github.com/Hammour-steak/VideoPhysEdit.git "$v"
fi
git -C "$v" rev-parse HEAD
git -C "$v" ls-files '*.py' '*.sh' '*.npz' '*.json'
grep -i 'coming soon' "$v/README.md" || echo "Review release status before using the fallback."

#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")/.."
source v0/env.sh mono
cd .v0/MonoPhysics/sam-3d-objects
python - <<'PY'
from huggingface_hub import snapshot_download
from pathlib import Path
repo='facebook/sam-3d-objects'
rev="2e73555018d2741ccd486e56c24fac41155a1dc6"
print(repo,rev,flush=True)
folder=Path('checkpoints')
snapshot_download(repo_id=repo,revision=rev,allow_patterns=['checkpoints/*'],local_dir=folder/'hf-download',max_workers=1)
target=folder/'hf'
if not target.exists():
    target.symlink_to('hf-download/checkpoints',target_is_directory=True)
assert (target/'pipeline.yaml').is_file()
PY

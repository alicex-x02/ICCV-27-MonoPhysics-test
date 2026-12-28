#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")/.."
source v0/env.sh sam3d-objects
py="$CONDA_PREFIX/bin/python"
"$py" -m pip install --no-deps 'https://github.com/Dao-AILab/flash-attention/releases/download/v2.8.3/flash_attn-2.8.3%2Bcu12torch2.7cxx11abiTRUE-cp311-cp311-linux_x86_64.whl'
cd .v0/MonoPhysics/sam-3d-objects
PYTHONPATH=. "$py" ../../../v0/sam_test.py
"$py" ../../../v0/gpu.py gsplat

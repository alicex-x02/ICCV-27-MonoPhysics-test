#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")/.."
source v0/env.sh sam3d-objects
cd .v0/MonoPhysics/sam-3d-objects
export PIP_EXTRA_INDEX_URL="https://download.pytorch.org/whl/cu121"
python -m pip install uv==0.14.0
export UV_CONCURRENT_DOWNLOADS=4 UV_HTTP_TIMEOUT=180
export UV_CACHE_DIR="$(uv cache dir)" HOME="$MAMBA_ROOT_PREFIX/sam-build-home"
mkdir -p "$HOME"
uv pip install --excludes ../../../v0/sam-exclude.txt --python "$CONDA_PREFIX/bin/python" --extra-index-url https://download.pytorch.org/whl/cu121 --index-strategy unsafe-best-match -e '.[dev]'
python -c 'import torch; print(torch.__version__,torch.cuda.get_arch_list()); print(torch.rand(2,device="cuda"))'
python -m pip install -e '.[p3d]'
export PIP_FIND_LINKS="https://nvidia-kaolin.s3.us-east-2.amazonaws.com/torch-2.5.1_cu121.html"
python -m pip install -e '.[inference]'
./patching/hydra

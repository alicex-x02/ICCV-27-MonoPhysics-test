#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")/.."
source v0/env.sh mono
python -m pip install -r v0/requirements.txt
build=$(mktemp -d "$MAMBA_ROOT_PREFIX/build.XXXXXX")
git -C .v0/MonoPhysics archive HEAD submodules | tar -x -C "$build"
cd "$build"
for src in submodules/knn submodules/diff_pixel_coords git+https://github.com/facebookresearch/pytorch3d.git@3556b4c061c2e85faa53415a7db8fd00bfe523ad git+https://github.com/nerfstudio-project/gsplat.git@v1.4.0; do
  unset NVCC_PREPEND_FLAGS
  if [[ "$src" == submodules/diff_pixel_coords ]]; then export NVCC_PREPEND_FLAGS="-include cstdint"; fi
  python -m pip install "$src" --no-build-isolation
done
python -m pip check

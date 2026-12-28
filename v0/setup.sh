#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")/.."
mkdir -p .v0/{logs,media}
url=https://github.com/daniel03c1/MonoPhysics.git
rev=ea780e066c3696edce511b572f6aa8ad38ba993a
git remote get-url upstream >/dev/null 2>&1 || git remote add upstream "$url"
test "$(git remote get-url upstream)" = "$url"
git fetch upstream main
test -d .v0/MonoPhysics || git worktree add --detach .v0/MonoPhysics "$rev"
test "$(git -C .v0/MonoPhysics rev-parse HEAD)" = "$rev"
checkout_dependency() {
  local dir=.v0/MonoPhysics/${1##*/}
  if [[ ! -e $dir ]]; then
    git clone --no-checkout "https://github.com/$1.git" "$dir"
    git -C "$dir" checkout --detach "$2"
  fi
  test "$(git -C "$dir" rev-parse HEAD)" = "$2"
}
checkout_dependency princeton-vl/SEA-RAFT 9137517ba24e628442aec097d3afe71d03503b75
checkout_dependency facebookresearch/sam-3d-objects f91db411c50efee93d8db7aeb323885650f6f722
if [[ ! -x .v0/bin/micromamba ]]; then
  curl -fsSL https://micro.mamba.pm/api/micromamba/linux-64/2.10.0 | tar -xj -C .v0 bin/micromamba
fi
export MAMBA_ROOT_PREFIX=/workspace/.mono-v0
if [[ ! -d $MAMBA_ROOT_PREFIX/envs/mono ]]; then
  .v0/bin/micromamba create -y -n mono -c nvidia/label/cuda-12.8.0 -c conda-forge python=3.10 pip cuda-toolkit=12.8.0
fi
if [[ ! -d $MAMBA_ROOT_PREFIX/envs/sam3d-objects ]]; then
  .v0/bin/micromamba create -y -f .v0/MonoPhysics/sam-3d-objects/environments/default.yml
fi
source v0/env.sh mono
python -m pip install torch==2.7.1 torchvision==0.22.1 --index-url https://download.pytorch.org/whl/cu128
bash v0/build.sh

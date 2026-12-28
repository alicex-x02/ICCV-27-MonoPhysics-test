#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")/.."
source v0/env.sh sam3d-objects
export CUDA_HOME="$MAMBA_ROOT_PREFIX/envs/mono"
export CPATH="$CUDA_HOME/targets/x86_64-linux/include" LIBRARY_PATH="$CUDA_HOME/targets/x86_64-linux/lib"
export UV_CONCURRENT_DOWNLOADS=4 UV_HTTP_TIMEOUT=240 UV_LINK_MODE=copy
export PATH="$CUDA_HOME/bin:$PATH"
py="$CONDA_PREFIX/bin/python"
uv="$CONDA_PREFIX/bin/uv"
"$uv" pip install --python "$py" --index https://download.pytorch.org/whl/cu128 torch==2.7.1+cu128 torchvision==0.22.1+cu128 torchaudio==2.7.1+cu128 xformers==0.0.31 'numpy<2'
"$py" -c 'import torch; print(torch.__version__,torch.cuda.get_arch_list(),torch.rand(2,device="cuda"))'
"$py" -m pip install ninja plyfile 'numpy<2' seaborn==0.13.2 gradio==5.49.0 kaolin==0.18.0 -f https://nvidia-kaolin.s3.us-east-2.amazonaws.com/torch-2.7.1_cu128.html
"$py" -m pip install --no-build-isolation git+https://github.com/facebookresearch/pytorch3d.git@75ebeeaea0908c5527e7b1e305fbc7681382db47
"$py" -m pip install --no-build-isolation git+https://github.com/nerfstudio-project/gsplat.git@2323de5905d5e90e035f792fe65bad0fedd413e7
cd .v0/MonoPhysics/sam-3d-objects
"$py" patching/hydra
"$py" -c 'import sys; sys.path.append("notebook"); from inference import Inference; print("SAM inference import OK")'

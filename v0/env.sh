export MAMBA_ROOT_PREFIX=/workspace/.mono-v0
export CONDA_PREFIX="$MAMBA_ROOT_PREFIX/envs/${1:-mono}"
export CUDA_HOME="$CONDA_PREFIX" PATH="$CONDA_PREFIX/bin:$PATH"
export CPATH="$CUDA_HOME/targets/x86_64-linux/include"
export LIBRARY_PATH="$CUDA_HOME/targets/x86_64-linux/lib"
export MAX_JOBS=8 TORCH_CUDA_ARCH_LIST=12.0

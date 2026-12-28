#!/bin/bash
set -euo pipefail
cd /workspace
mkdir -p logs scripts tools/blender outputs/01_videocos_demo data/videocos_demo experiments/01_videocos_demo
apt-get update -qq
DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends python3.12-venv python3.12-dev build-essential curl ca-certificates git xz-utils libx11-6 libxi6 libxrender1 libxfixes3 libxkbcommon0 libsm6 libgl1 libegl1 libxxf86vm1 libxrandr2 libxcursor1 libxinerama1 libgomp1 unzip ffmpeg
if [ "$(id -u)" = 0 ] && [ ! -d outputs/01_videocos_demo/sandbox ]; then install -d -o ubuntu -g ubuntu outputs/01_videocos_demo/sandbox; fi
test -x .venv/bin/python || python3.12 -m venv .venv
.venv/bin/pip install --timeout 240 --retries 6 torch==2.8.0 torchvision==0.23.0 --index-url https://download.pytorch.org/whl/cu128

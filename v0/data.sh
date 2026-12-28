#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")/.."
source v0/env.sh mono
cd .v0/MonoPhysics
if [[ ! -d data/Vid2Sim/bell ]]; then python ../../v0/bell.py; fi
python ../../v0/check_data.py
if [[ -s ../media/input.mp4 ]]; then exit 0; fi
ffmpeg -nostdin -n -v error -framerate 20 -i data/Vid2Sim/bell/data/a_2_%d.png -frames:v 16 -pix_fmt yuv420p -c:v libx264 ../media/input.mp4

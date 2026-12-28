#!/bin/bash
set -euo pipefail
cd /workspace
out=$PWD/outputs/01_videocos_demo/scn02900
src=$PWD/third_party/VideoCoS/demo/examples/T5/scn02900

if [ "$(id -u)" = 0 ]; then
  test -d "$out" || install -d -o ubuntu -g ubuntu -m 755 "$out"
  runner=(runuser -u ubuntu --)
else
  mkdir -p "$out"
  runner=()
fi
nvidia-smi --query-gpu=timestamp,memory.used,utilization.gpu --format=csv -lms 500 >logs/demo_gpu.csv &
pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
time "${runner[@]}" env -i HOME=/tmp PATH=/usr/bin:/bin tools/blender/blender-4.5.14-linux-x64/blender -b --factory-startup -Y "$src/scene.blend" -t 16 --python-exit-code 4 -P scripts/render_demo.py -- "$out" >logs/demo_render.log 2>&1
read -r fps first count < <(python3.12 -c 'import json,sys; d=json.load(open(sys.argv[1])); print(d["fps"],d["frames"][0],d["written"])' "$out/render.json")
ffmpeg -loglevel error -y -framerate "$fps" -start_number "$first" -i "$out/frames/frame_%06d.png" -frames:v "$count" -c:v libx264 -crf 16 -pix_fmt yuv420p "$out/demo.mp4"
ffprobe -v error -show_entries stream=width,height,nb_frames,duration "$out/demo.mp4"

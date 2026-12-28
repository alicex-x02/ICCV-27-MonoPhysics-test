#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")/.."
stage=${1:?use init, smoke or full}
if [[ $stage == init ]]; then source v0/env.sh sam3d-objects; else source v0/env.sh mono; fi
cd .v0/MonoPhysics
mkdir -p ../logs
tag="../logs/${stage}-$(date -u +%Y%m%dT%H%M%SZ)"
exec > >(tee "$tag.log") 2>&1
export PYTHONUNBUFFERED=1
ply=init_ply/bell/cam02/gaussians_cam.ply
case $stage in
init)
  test ! -e "$ply" || { echo "Keep existing PLY"; exit 1; }
  python make_init_ply.py --sam3d-repo "$PWD/sam-3d-objects" --dataset vid2sim --root data/Vid2Sim --object bell --cam 2 --out init_ply/bell/cam02
  sha256sum "$ply"
  test -s init_ply/bell/cam02/compare.png
  exit;;
smoke)
  cfg=../smoke-vid2sim.json
  python -c 'import json; c=json.load(open("config/vid2sim.json")); c["physics"]["n_iters"]=2; json.dump(c,open("../smoke-vid2sim.json","w"))'
  out=output/smoke-bell;;
full)
  cfg=config/vid2sim.json
  out=output/bell;;
*) exit 2;;
esac
test -s "$ply" || { echo "Missing $ply"; exit 1; }
test ! -e "$out/run" || { echo "Existing run detected; preserving it"; exit 1; }
nvidia-smi --query-gpu=timestamp,memory.used --format=csv,noheader,nounits -lms 200 >"$tag.csv" &
monitor=$!
trap 'kill "$monitor" 2>/dev/null || true; echo "elapsed_s=$SECONDS"; awk -F, "{if (\$2>m)m=\$2}END{print \"sampled_device_peak_MiB\",m}" "$tag.csv"' EXIT
SECONDS=0
python inv_problem.py -c "$cfg" -s data/Vid2Sim/bell -m "$out" --init_ply "$ply" --cam_idx 2
test -s "$out/run/predictions.json"
test -s "$out/run/performance.json"

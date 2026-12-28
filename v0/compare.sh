#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")/../.v0/MonoPhysics"
base=output/bell
for f in 00000 00015 00016 00023; do
  file=2_${f}_wobg.png
  ffmpeg -v error -n -i "$base/bell_img_gt/$file" -i "$base/run/images/$file" -filter_complex hstack -frames:v 1 "../media/gt-pred-$f.png"
done

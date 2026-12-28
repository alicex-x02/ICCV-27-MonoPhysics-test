#!/bin/bash
set -eu
cd /workspace
for mode in CPU CUDA; do
    tools/blender/blender-4.5.14-linux-x64/blender -b --factory-startup --debug-cycles --python-exit-code 1 -P scripts/test_blender.py -- "$mode" >"logs/blender_$mode.log" 2>&1
done

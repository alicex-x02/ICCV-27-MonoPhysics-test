#!/bin/bash
set -euo pipefail
cd /workspace
O=outputs/02_physics_trajectory
S=scripts/physics
B=tools/blender/blender-4.5.14-linux-x64/blender
P=.venv-physics/bin/python
F=third_party/VideoCoS/demo/examples/T7/T7_0001_left_ball-and-block-fall/scene.blend
mkdir -p "$O/meshes"
test -x "$P" || python3.12 -m venv .venv-physics
"$P" -m pip install -r configs/physics/requirements.txt
bash "$S/analyze_videophysedit.sh"
test "$(git -C third_party/VideoCoS rev-parse HEAD)" = 91e105d6c9637030207d31c249937960ebd35507
echo "e482c9ca6b90978460eafa1c478697156899ff5d6da82b80ac0ab24390650d1b  $F" >"$O/source.sha256"
sha256sum -c "$O/source.sha256"
b() {
    "$B" -b --factory-startup -Y "$1" --python-exit-code 1 -P "$S/$2.py" -- "$3" >"$O/$2_$3.log" 2>&1
}
"$B" -b --factory-startup -Y --python-exit-code 1 -P "$S/inspect_demo_scenes.py" >"$O/inspect.log" 2>&1
b "$F" extract_blender_scene original
"$P" "$S/simulate_trajectory.py" | tee "$O/physics.log"
for t in baseline edited; do
    b "$F" apply_trajectory "$t"
    b "$O/$t.blend" extract_blender_scene "$t"
done
"$P" "$S/validate_trajectory.py"
b "$F" render_comparison original
for t in baseline edited; do b "$O/$t.blend" render_comparison "$t"; done
bash "$S/encode.sh" | tee "$O/video_check.txt"
sha256sum -c "$O/source.sha256"

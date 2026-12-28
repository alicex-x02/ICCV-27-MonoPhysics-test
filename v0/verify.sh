#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")/.."
source v0/env.sh mono
nvcc --version
python -m pip check
python v0/ti_test.py
for op in knn diff p3d gsplat; do python v0/gpu.py "$op"; done
cd .v0/MonoPhysics
python - <<'PY'
from make_init_ply import iter_vid2sim
v=list(iter_vid2sim('data/Vid2Sim'))[2]
assert (v.object,v.cam)==('bell',2)
print(v.object,v.cam,v.mask.sum(),v.K.tolist())
from scene.dataset_readers import readVid2SimData
frames=readVid2SimData('data/Vid2Sim/bell',False)
print('views',len(frames))
assert len(frames)==384
import inv_problem
PY
PYTHONPATH=. python ../../v0/flow_test.py

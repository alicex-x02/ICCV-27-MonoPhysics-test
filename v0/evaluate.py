"""Read full-run exports only. Preserve upstream metric names and values."""
from pathlib import Path
import json
import math
root=Path(__file__).resolve().parents[1]/'.v0/MonoPhysics'
run=root/'output/bell/run'
pred=json.loads((run/'predictions.json').read_text())
metrics=json.loads((run/'performance.json').read_text())
cfg=json.loads((root/'config/vid2sim.json').read_text())
loss=pred['losses']
assert len(loss)==cfg['physics']['n_iters'] and all(map(math.isfinite,loss))
gt=(root/'data/Vid2Sim/bell/gt_phys_params.yaml').read_text().splitlines()
E,nu=[float(row.split()[1]) for row in gt[:2]]
mat=pred['mat_params']
print(json.dumps(dict(official=metrics,estimated=mat,gt=dict(E=E,nu=nu),
                      additional_absolute_E_error=abs(mat['E']-E),
                      loss=dict(first=loss[0],last=loss[-1],minimum=min(loss))),
                 indent=2,allow_nan=False))

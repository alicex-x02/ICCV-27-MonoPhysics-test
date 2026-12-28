import json
import sys
import time
from pathlib import Path
import bpy

out = Path(sys.argv[-1])
sys.path.insert(0, '/workspace/third_party/VideoCoS/reasoning')
from harness.blender import live

s = bpy.context.scene
s.frame_set(s.frame_start)
cam = s.camera
meta = dict(camera=cam.name, lens_mm=cam.data.lens, matrix_world=[list(r) for r in cam.matrix_world],
            objects={o.name:o.type for o in s.objects}, frames=[s.frame_start,s.frame_end],
            resolution=[s.render.resolution_x,s.render.resolution_y], fps=s.render.fps/s.render.fps_base)
(out/'scene.json').write_text(json.dumps(meta, indent=2))
print(meta['frames'], meta['resolution'], flush=True)
start = time.monotonic()
result = live.render({'directory':str(out/'frames'), 'samples':32})
result['seconds'] = time.monotonic()-start
(out/'render.json').write_text(json.dumps(result, indent=2))

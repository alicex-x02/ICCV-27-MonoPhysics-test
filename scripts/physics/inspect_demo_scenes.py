import bpy, json
import numpy as np
from pathlib import Path

out = Path('/workspace/outputs/02_physics_trajectory')
results = {}
for path in sorted(Path('/workspace/third_party/VideoCoS/demo/examples').glob('*/*/scene.blend')):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    s = bpy.context.scene
    objs = [o for o in s.objects if o.type == 'MESH' or o == s.camera]
    movement = set()
    for f in range(s.frame_start, s.frame_end+1):
        s.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        m = np.array([o.evaluated_get(dg).matrix_world for o in objs])
        if f == s.frame_start:
            start = m
        movement.update(o.name for o, diff in zip(objs, abs(m-start)) if diff.max()>1e-4)
    c = s.camera
    results[path.parent.name] = dict(objects=len(s.objects), meshes=len(objs)-1,
        moving=sorted(movement-{c.name}), camera=[c.name,c.data.type,c.data.lens,c.name in movement],
        frames=[s.frame_start,s.frame_end],fps=s.render.fps/s.render.fps_base,
        size=[s.render.resolution_x,s.render.resolution_y],
        rigid={o.name:[o.rigid_body.type,o.rigid_body.collision_shape] for o in objs if o.rigid_body},
        keys=[o.name for o in objs if o.animation_data and o.animation_data.action],
        vertices={o.name:len(o.data.vertices) for o in objs if o.type=='MESH'})
    (out/'survey.json').write_text(json.dumps(results,indent=2))

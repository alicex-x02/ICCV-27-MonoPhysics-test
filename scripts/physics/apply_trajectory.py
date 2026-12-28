import bpy, json, sys
from pathlib import Path
from mathutils import Quaternion

out = Path('/workspace/outputs/02_physics_trajectory')
tag = sys.argv[-1]
data = json.loads((out/(tag+'_trajectory.json')).read_text())
s = bpy.context.scene
assert data['mapping'][str(data['body_id'])] == data['object_id']
o = s.objects[data['object_id']]
assert not o.parent and not o.constraints and tuple(o.scale)==(1,1,1)
assert data['quaternion']=='xyzw' and data['fps']==s.render.fps/s.render.fps_base
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active=o
o.select_set(True)
bpy.ops.rigidbody.object_remove()
assert not o.rigid_body
o.animation_data_clear()
o.rotation_mode='QUATERNION'
prev=None
for f,row in enumerate(data['frames'],s.frame_start):
    assert f==row['frame'] and abs((f-s.frame_start)/data['fps']-row['time'])<1e-8
    x,y,z,w=row['rotation']
    q=Quaternion((w,x,y,z)).normalized()
    if prev and prev.dot(q)<0:
        q.negate()
    prev=q
    o.location=row['position']
    o.rotation_quaternion=q
    for path in ('location','rotation_quaternion'):
        o.keyframe_insert(data_path=path,frame=f)
assert f==s.frame_end
for fc in o.animation_data.action.fcurves:
    for k in fc.keyframe_points:
        k.interpolation='LINEAR'
s.frame_set(s.frame_start)
bpy.ops.wm.save_as_mainfile(filepath=str(out/(tag+'.blend')),copy=True)

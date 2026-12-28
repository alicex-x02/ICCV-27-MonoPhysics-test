import bpy, sys, json, hashlib
from pathlib import Path
from mathutils import Vector, Quaternion

out = Path('/workspace/outputs/02_physics_trajectory')
s = bpy.context.scene
fps = s.render.fps / s.render.fps_base
info = dict(fps=fps, frames=[s.frame_start,s.frame_end],unit=s.unit_settings.scale_length,
            gravity=list(s.gravity), objects={}, camera=s.camera.name, lens=s.camera.data.lens,
            images=sorted(i.name for i in bpy.data.images if i.source=='FILE'))
tracks = dict(quaternion="xyzw", axes="world Z up", units="m, s, rad", frames=[])
for f in range(s.frame_start,s.frame_end+1):
    s.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    poses = {}
    for o in s.objects:
        e = o.evaluated_get(dg)
        m = e.matrix_world.copy()
        x,q,k = m.decompose()
        poses[o.name] = dict(position=list(x),rotation=[q.x,q.y,q.z,q.w],scale=list(k),matrix=[list(r) for r in m])
        if f != s.frame_start:
            continue
        rb = o.rigid_body
        item = dict(id=o.name,type=o.type, parent=o.parent.name if o.parent else None,
                    constraints=[c.type for c in o.constraints], bbox=[list(m@Vector(v)) for v in o.bound_box],
                    materials=[slot.name for slot in o.material_slots], **poses[o.name],
                    rigid={a:getattr(rb,a) for a in ('type','mass','friction','restitution','collision_shape','kinematic','enabled','linear_damping','angular_damping')} if rb else None)
        if o.type=='LIGHT':
            item['light']=[o.data.type,o.data.energy,list(o.data.color),o.data.size]
        if o.type=='MESH':
            mesh=e.to_mesh()
            mesh.calc_loop_triangles()
            data=''.join('v %s %s %s\n'%tuple(m@v.co) for v in mesh.vertices)
            data+=''.join('f %d %d %d\n'%tuple(i+1 for i in t.vertices) for t in mesh.loop_triangles)
            item['mesh']=o.name.replace('/','_')+'.obj'
            item['sha256']=hashlib.sha256(data.encode()).hexdigest()
            if sys.argv[-1]=='original':
                (out/'meshes'/item['mesh']).write_text(data)
            e.to_mesh_clear()
        info['objects'][o.name]=item
    tracks['frames'].append(dict(frame=f,time=(f-s.frame_start)/fps,objects=poses))
for name,item in info['objects'].items():
    a,b=[d['objects'][name] for d in tracks['frames'][:2]]
    item['velocity']=list((Vector(b['position'])-Vector(a['position']))*fps)
    def quat(p):
        q=p['rotation']
        return Quaternion([q[3],*q[:3]])
    dq=quat(b)@quat(a).inverted()
    if dq.w<0: dq.negate()
    item['omega']=list(dq.axis*(dq.angle*fps))
tag=sys.argv[-1]
(out/('scene_info.json' if tag=='original' else tag+'_info.json')).write_text(json.dumps(info,indent=2))
(out/(tag+('_trajectory.json' if tag=='original' else '_evaluated.json'))).write_text(json.dumps(tracks))

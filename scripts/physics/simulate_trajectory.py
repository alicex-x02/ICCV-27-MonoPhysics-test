from build_physics_scene import build, out, cfg, scene, target
import json
import pybullet as p


def simulate(edited):
    ball, ids, value = build(edited)
    first,last = scene['frames']
    fps = scene['fps']
    assert cfg['hz'] % fps == 0 and scene['unit']==1
    steps = int(cfg['hz']/fps)
    samples, contacts = [], {}
    for f in range(first,last+1):
        for j in range(steps if f>cfg['release_frame'] else 0):
            p.stepSimulation()
            for c in p.getContactPoints(bodyA=ball):
                name=ids[c[2]]
                a=contacts.setdefault(name,dict(first_s=(f-first-1+(j+1)/steps)/fps,max_depth=0))
                a['max_depth']=max(a['max_depth'],-c[8])
        x,q=p.getBasePositionAndOrientation(ball)
        v,w=p.getBaseVelocity(ball)
        if f < cfg['release_frame']: v=(0.,0.,0.)
        samples.append(dict(frame=f,time=(f-first)/fps,position=x,rotation=q,velocity=v,omega=w))
    return dict(object_id=target,body_id=ball,mapping=ids,quaternion='xyzw',axes='world RH Z up',
                units='m, s, rad, kg',fps=fps,dt=1/cfg['hz'],restitution=value,contacts=contacts,frames=samples)


p.connect(p.DIRECT)
for tag in ['baseline','edited']:
    result=simulate(tag=='edited')
    assert result==simulate(tag=='edited')
    print(tag,'repeat identical',result['contacts'],result['frames'][-1]['position'])
    (out/(tag+'_trajectory.json')).write_text(json.dumps(result,indent=2))
p.disconnect()

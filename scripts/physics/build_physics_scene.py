from pathlib import Path
import json
import pybullet as p

out = Path('outputs/02_physics_trajectory')
cfg = json.loads(Path('configs/physics/ball.json').read_text())
scene = json.loads((out/'scene_info.json').read_text())
target = cfg['target']
obj = scene['objects'][target]


def build(edited):
    p.resetSimulation()
    p.setGravity(*scene['gravity'])
    p.setTimeStep(1/cfg['hz'])
    p.setPhysicsEngineParameter(numSolverIterations=180,restitutionVelocityThreshold=0, deterministicOverlappingPairs=1)
    ids = {}
    for name in cfg['colliders']:
        item = scene['objects'][name]
        shape = p.createCollisionShape(p.GEOM_MESH, fileName=str(out/'meshes'/item['mesh']),
                                       flags=p.GEOM_FORCE_CONCAVE_TRIMESH)
        body = p.createMultiBody(0, shape)
        ids[body] = name
        rb = item['rigid'] or {}
        p.changeDynamics(body,-1,lateralFriction=rb.get('friction',0.5),
                         restitution=cfg['pillow_restitution'] if 'pillow' in name else rb.get('restitution',0))
    r = obj['rigid']
    shape = p.createCollisionShape(p.GEOM_SPHERE,radius=cfg['radius'])
    ball = p.createMultiBody(r['mass'],shape,basePosition=obj['position'],baseOrientation=obj['rotation'])
    ids[ball] = target
    v = list(obj['velocity'])
    v[1] += cfg['launch_y']
    p.resetBaseVelocity(ball,v,obj['omega'])
    value = cfg['edited_restitution'] if edited else r['restitution']
    p.changeDynamics(ball,-1,lateralFriction=r['friction'],restitution=value,
                     linearDamping=r['linear_damping'],angularDamping=r['angular_damping'])
    return ball, ids, value

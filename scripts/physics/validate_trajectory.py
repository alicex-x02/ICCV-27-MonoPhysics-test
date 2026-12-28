import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from build_physics_scene import scene,target,out


def load(name):
    return json.loads((out/(name+'.json')).read_text())


def array(rows, key):
    return np.array([r[key] for r in rows])


def angle(a,b):
    a=a/np.linalg.norm(a,axis=-1,keepdims=True)
    b=b/np.linalg.norm(b,axis=-1,keepdims=True)
    return np.degrees(2*np.arccos(np.clip(abs((a*b).sum(-1)),0,1)))


original=load('original_trajectory')['frames']
ref=[r['objects'][target] for r in original]
tracks={'original':ref}
stats={}
for tag in ['baseline','edited']:
    info=load(tag+'_info')
    rows=load(tag+'_trajectory')['frames']
    actual=load(tag+'_evaluated')['frames']
    assert len(actual)==len(rows)==len(original)==90
    assert info['images']==scene['images'] and info['lens']==scene['lens']
    for name,ob in scene['objects'].items():
        new=info['objects'][name]
        assert ob['materials']==new['materials'] and ob.get('sha256')==new.get('sha256')
        if name!=target:
            assert ob==new
            assert all(a['objects'][name]==b['objects'][name] for a,b in zip(original,actual))
    picked=[r['objects'][target] for r in actual]
    x=array(rows,'position')
    q=array(rows,'rotation')
    e=np.linalg.norm(x-array(picked,'position'),axis=1)
    r=angle(q,array(picked,'rotation'))
    assert e.max()<1e-5 and r.max()<1e-3
    assert np.allclose(x[0],ref[0]['position']) and angle(q[0],np.array(ref[0]['rotation']))<1e-5
    assert all(np.allclose(rows[0][k],0) for k in ('velocity','omega'))
    depth=max(c['max_depth'] for c in load(tag+'_trajectory')['contacts'].values())
    assert depth<0.003 and min(x[:,2])>-.054
    stats[tag]=dict(max_error_m=e.max(),mean_error_m=e.mean(),max_error_deg=r.max(),
                    mean_error_deg=r.mean(),path_m=np.linalg.norm(np.diff(x,axis=0),axis=1).sum(),
                    rotation_deg=angle(q[1:],q[:-1]).sum(),depth_m=depth)
    tracks[tag]=rows
a,b=tracks['baseline'],tracks['edited']
assert a[:52]==b[:52]
d=np.linalg.norm(array(a,'position')-array(b,'position'),axis=1)
rot=angle(array(a,'rotation'),array(b,'rotation'))
stats['difference']=dict(max_m=d.max(),mean_m=d.mean(),frame=int(d.argmax()+1),
                         max_deg=rot.max(),mean_deg=rot.mean(),height_gap_m_57=a[56]['position'][2]-b[56]['position'][2])
print(json.dumps(stats,indent=2))
(out/'metrics.json').write_text(json.dumps(stats,indent=2))
t=array(a,'time')
fig=plt.figure(figsize=(9,6),layout='constrained')
ax=fig.add_subplot(projection='3d')
fig2,dist=plt.subplots(figsize=(9,4.5),layout='constrained')
for (label,rows),color in zip(tracks.items(),['#667085','#007a83','#d84d20']):
    x=array(rows,'position')
    ax.plot(*x.T,label=label,color=color,lw=2.5)
    dist.plot(t,np.r_[0,np.linalg.norm(np.diff(x,axis=0),axis=1).cumsum()],label=label,color=color,lw=2.5)
ax.set(xlabel='X (m)',ylabel='Y (m)',zlabel='Z (m)',title='Tennis ball | world trajectory')
ax.set_box_aspect([.6,.3,.55])
ax.legend()
dist.plot(t,d,'--',color='#7655ac',label='A/B separation')
dist.set(xlabel='Time (s)',ylabel='Distance (m)',title='Tennis ball | cumulative travel and separation')
dist.legend()
dist.grid(alpha=.2)
fig.savefig(out/'trajectory_3d.png',dpi=160)
fig2.savefig(out/'distance.png',dpi=160)

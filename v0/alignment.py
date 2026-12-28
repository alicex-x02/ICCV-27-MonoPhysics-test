"""Render saved PLY alpha independently for a diagnostic IoU, not a paper metric."""
from pathlib import Path
from plyfile import PlyData
import torch
import numpy as np
import gsplat
from PIL import Image
import json

root=Path(__file__).resolve().parents[1]/'.v0/MonoPhysics'
scene=root/'data/Vid2Sim/bell'
mask=np.asarray(Image.open(scene/'data/a_2_0.png'))[:,:,3]>127
h,w=mask.shape
f=.5*w/np.tan(.5*json.loads((scene/'transforms_train.json').read_text())['camera_angle_x'])
K=torch.tensor([[[f,0,w/2],[0,f,h/2],[0,0,1]]],dtype=torch.float32,device='cuda')
for tag in ('_raw',''):
    v=PlyData.read(root/f'init_ply/bell/cam02/gaussians_cam{tag}.ply')['vertex']
    def fields(*names):
        return torch.tensor(np.stack([v[n] for n in names],axis=1),device='cuda',dtype=torch.float32)
    xyz=fields('x','y','z')
    q=fields(*(f'rot_{i}' for i in range(4)))
    s=fields(*(f'scale_{i}' for i in range(3))).exp()
    a=fields('opacity').flatten().sigmoid()
    assert all(torch.isfinite(t).all() for t in (xyz,q,s,a))
    _,alpha,_=gsplat.rasterization(xyz,q,s,a,torch.ones_like(xyz),torch.eye(4,device='cuda')[None],K,w,h,near_plane=.01,far_plane=1e10)
    pred=alpha[0,:,:,0].cpu().numpy()>.5
    print(tag or 'refined',len(xyz),'mask',mask.sum(),'render',pred.sum(),'IoU',(mask&pred).sum()/(mask|pred).sum())

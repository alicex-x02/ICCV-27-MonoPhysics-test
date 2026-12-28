"""Read-only V0-02 diagnostics. Run from the research repository in the SAM environment."""
from pathlib import Path
import hashlib, json, time, subprocess, sys, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from plyfile import PlyData

root = Path('.v0/MonoPhysics')
scene = root/'data/Vid2Sim/bell'
folder = root/'init_ply/bell/cam02'
out = Path('experiments/V0-02_alignment')
vis = out/'visualization'
vis.mkdir(exist_ok=True)
old = json.loads((out.parent/'V0-01_preflight/RESULTS.json').read_text())
paths = {'raw': folder/'gaussians_cam_raw.ply', 'aligned': folder/'gaussians_cam.ply'}
def hashes():
    return {k: hashlib.sha256(p.read_bytes()).hexdigest() for k,p in paths.items()}

before = hashes()
assert all(before[k] == old['ply'][p.name]['sha256'] for k,p in paths.items())
img = folder/'compare.png'
im = Image.open(img)
im.load()
sig = img.read_bytes()[:8].hex()
assert sig == '89504e470d0a1a0a'
ck = root/'sam-3d-objects/checkpoints/hf'
config = (ck/'pipeline.yaml').read_text()
files = re.findall(r'^\w+_ckpt_path: (\S+)',config,re.M)
assert files and all((ck/f).stat().st_size for f in files)
result = dict(id='V0-02', utc=time.strftime('%FT%TZ',time.gmtime()), before=before,
    compare=dict(bytes=img.stat().st_size,signature=sig,resolution=im.size,decode='PASS'),
    checkpoint_paths=files,encoder_bytes={p.name:p.stat().st_size for p in ck.glob('ss_encoder.*')},
    camera=2,frame=0,threshold=0.5)
def memory():
    return int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.used','--format=csv,noheader,nounits']))

gpu = result['gpu'] = dict(baseline_MiB=memory())
start = time.monotonic()
monitor = subprocess.Popen(['nvidia-smi','--query-gpu=memory.used','--format=csv,noheader,nounits','-lms','100'],stdout=subprocess.PIPE,text=True)
subprocess.run([sys.executable,'v0/alignment.py'],check=True)
gpu['alignment_seconds']=time.monotonic()-start
import torch
import gsplat
result.update(torch=torch.__version__,gsplat=gsplat.__version__,gpu_name=torch.cuda.get_device_name())
rgba = np.asarray(Image.open(scene/'data/a_2_0.png'))
gt = rgba[:,:,3]>127
h,w = gt.shape
f = .5*w/np.tan(.5*json.loads((scene/'transforms_train.json').read_text())['camera_angle_x'])
K = torch.tensor([[[f,0,w/2],[0,f,h/2],[0,0,1]]],dtype=torch.float32,device='cuda')
result['K']=K[0].tolist()
def stats(x):
    return dict(zip(['min','median','max','mean','std'],map(float,[x.min(),np.median(x),x.max(),x.mean(),x.std()])))
def box(m):
    y,x=np.where(m)
    return np.array([x.min(),y.min(),x.max()+1,y.max()+1])
def area(b):
    return int(np.maximum(0,b[2:]-b[:2]).prod())
def centroid(m):
    return np.argwhere(m).mean(0)[::-1]
def metrics(alpha):
    pred=alpha>.5
    a,b=box(gt),box(pred)
    i=area(np.r_[np.maximum(a[:2],b[:2]),np.minimum(a[2:],b[2:])])
    inter,union=int((gt&pred).sum()),int((gt|pred).sum())
    return dict(gt_area=int(gt.sum()),pred_area=int(pred.sum()),intersection=inter,union=union,
        iou=inter/union,dice=2*inter/(inter+union),centroid_px=float(np.linalg.norm(centroid(gt)-centroid(pred))),
        gt_xy=centroid(gt).tolist(),pred_xy=centroid(pred).tolist(),gt_box=a.tolist(),pred_box=b.tolist(),
        box_iou=i/(area(a)+area(b)-i),threshold_iou={str(t):float((gt&(alpha>t)).sum()/(gt|(alpha>t)).sum()) for t in (.25,.5,.75)})
def tile(arr,title):
    im=Image.fromarray(arr)
    draw=ImageDraw.Draw(im)
    draw.rectangle((0,0,w,32),fill=(18,28,42))
    draw.text((10,6),title,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',16),fill='white')
    return im
def mono(m):
    return np.repeat(m[:,:,None],3,axis=2).astype('uint8')*255
def panel(images,name,cols):
    canvas=Image.new('RGB',(w*cols,h*(len(images)//cols)))
    for j,image in enumerate(images):
        canvas.paste(image,(j%cols*w,j//cols*h))
    canvas.save(vis/name)

xyzs=[]; quats=[]; rows=[]; errors=[]; views=[]
for key,path in paths.items():
    v=PlyData.read(path)['vertex'].data
    def fields(*names):
        return torch.tensor(np.stack([v[n] for n in names],1),device='cuda')
    xyz=fields('x','y','z')
    q=fields(*(f'rot_{i}' for i in range(4)))
    s=fields(*(f'scale_{i}' for i in range(3))).exp()
    a=fields('opacity').flatten().sigmoid()
    colors=(fields(*(f'f_dc_{i}' for i in range(3)))*.28209479177387814+.5).clamp(0,1)
    x=xyz.cpu().numpy().astype(float)
    xyzs.append(x);quats.append(q.cpu().numpy())
    info=result[key]=dict(count=len(v),minimum=x.min(0).tolist(),maximum=x.max(0).tolist(),
        extent=np.ptp(x,0).tolist(),mean=x.mean(0).tolist(),scale=stats(s.cpu().numpy()),opacity=stats(a.cpu().numpy()),
        nan=sum(int(np.isnan(v[n]).sum()) for n in v.dtype.names),inf=sum(int(np.isinf(v[n]).sum()) for n in v.dtype.names))
    def render(mat):
        rgb,alp,_=gsplat.rasterization(xyz,q,s,a,colors,mat[None],K,w,h,near_plane=.01,far_plane=1e10,render_mode='RGB')
        assert torch.isfinite(rgb).all() and torch.isfinite(alp).all()
        return ((rgb+1-alp)[0].clamp(0,1).cpu().numpy()*255).astype('uint8'),alp[0,:,:,0].cpu().numpy()
    mat=torch.eye(4,device='cuda')
    rgb,alpha=render(mat)
    info.update(metrics(alpha))
    print(key,info,flush=True)
    label=key.title()+'   IoU %.5f'%info['iou']
    pred=alpha>.5
    overlay=np.stack([pred,gt,np.zeros_like(gt)],2).astype('uint8')*255
    error=overlay.copy()
    error[gt&pred]=0
    overlay=tile(overlay,label+'   GT + prediction')
    overlay.save(vis/(key+'_overlay.png'))
    rows.extend([tile(rgb,label+'   RGB'),tile(mono(pred),label+'   alpha > 0.5'),overlay])
    errors.append(tile(error,label+'   FP red / FN green'))
    if key=='raw':
        center=xyz.mean(0)
    theta=np.deg2rad(20)
    c,b=np.cos(theta),np.sin(theta)
    mat[:3,:3]=mat.new_tensor([[c,0,b],[0,1,0],[-b,0,c]])
    mat[:3,3]=center-mat[:3,:3]@center
    result['synthetic_view_matrix']=mat.tolist()
    views.append(tile(render(mat)[0],key.title()+'   yaw +20 deg | no GT'))
torch.cuda.synchronize()
monitor.terminate()
samples=[int(x) for x in monitor.communicate()[0].splitlines() if x.isdigit()]
gpu.update(sampled_peak_MiB=max(samples),interval_ms=100,samples=len(samples),diagnostic_seconds=time.monotonic()-start,cuda_errors=0,oom=False)
X,Y=xyzs
u,_,vt=np.linalg.svd((X-X.mean(0)).T@(Y-Y.mean(0)))
R=u@np.diag([1,1,np.linalg.det(u@vt)])@vt
res=(X-X.mean(0))@R-(Y-Y.mean(0))
result['change']=dict(center_delta=(Y.mean(0)-X.mean(0)).tolist(),extent_ratio=(np.ptp(Y,0)/np.ptp(X,0)).tolist(),
    same_quaternions=np.array_equal(*quats),rotation_deg=float(np.rad2deg(np.arccos(np.clip((np.trace(R)-1)/2,-1,1)))),
    rotation_column=R.T.tolist(),rigid_rmse=float(np.sqrt((res**2).sum(1).mean())))
label='Raw %.5f   Aligned %.5f'%(result['raw']['iou'],result['aligned']['iou'])
legend=tile(np.zeros_like(rgba[:,:,:3]),'Camera 2   |   Frame 0   |   Mask IoU')
draw=ImageDraw.Draw(legend)
for j,(txt,color) in enumerate([('Ground truth','lime'),('Prediction','red'),('Intersection','yellow'),(label,'white')]):
    draw.text((18,100+58*j),txt,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',20),fill=color)
panel([tile(rgba[:,:,:3],'GT RGB   '+label),tile(mono(gt),'GT mask   '+label),legend]+rows,'comparison.png',3)
panel(errors,'mask_error.png',2)
panel(views,'synthetic_view.png',2)
result['after']=hashes()
assert before==result['after']
print(json.dumps(result,allow_nan=False))
(out/'RESULTS.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')

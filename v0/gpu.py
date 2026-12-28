import torch as t
import torchvision
import sys
print(t.__version__,torchvision.__version__,t.cuda.get_device_name(),t.cuda.get_device_capability())
t.manual_seed(1)
p=t.rand(512,3,device='cuda')
op=sys.argv[1]
if op=='knn':
    import knn
    ids=knn.knn_cross_3d(p,p[:16].clone(),1)
    assert t.equal(ids.flatten(),t.arange(16,device='cuda'))
elif op=='diff':
    from diff_pixel_coords import rasterize_pixel_coords, PixelCoordSettings
    settings=PixelCoordSettings(32,32,1.,1.,1.,t.eye(4,device='cuda'),t.eye(4,device='cuda'),0,p.new_zeros(3),False,False,False)
    means=p.new_tensor([[0.01,0.01,0.8]],requires_grad=True)
    coords,radii=rasterize_pixel_coords(means,p.new_zeros((1,3)),p.new_zeros((1,1,3)),p.new_full((1,1),0.9),p.new_full((1,3),.1),p.new_tensor([[1.,0,0,0]]),p.new_empty(0),settings)
    assert radii.item()>0 and t.isfinite(coords).all()
    coords.square().sum().backward()
    assert t.isfinite(means.grad).all()
    print('gradient',means.grad)
elif op=='p3d':
    from pytorch3d.ops import knn_points
    assert knn_points(p[None],p[None]).dists.max()<1e-6
elif op=='gsplat':
    from gsplat import rasterization
    rgb,alpha,_=rasterization(p+.5,p.new_tensor([[1.,0,0,0]]).repeat(512,1),t.ones_like(p)*.1,p[:,0].contiguous(),p,t.eye(4,device='cuda')[None],p.new_tensor([[[16.,0,16],[0,16,16],[0,0,1]]]),32,32)
    assert t.isfinite(rgb).all() and alpha.max()>0
else:
    raise ValueError(op)
t.cuda.synchronize()
print(op,'CUDA OK')

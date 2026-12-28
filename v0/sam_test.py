"""Run inside SAM checkout with its Python. No checkpoints or optimization."""
import sys
sys.path.append('notebook')
from inference import Inference
from sam3d_objects.utils.visualization import SceneVisualizer
import torch
import spconv.pytorch as sp
from pytorch3d.ops import knn_points
import gsplat
print('SAM Inference import OK',gsplat.__version__,torch.__version__)
xyz=torch.rand(1,16,3,device='cuda')
assert knn_points(xyz,xyz).dists.max()<1.e-6
idx=torch.tensor([[0,1,1,1],[0,1,1,2]],device='cuda',dtype=torch.int32)
value=sp.SparseConvTensor(torch.ones(2,16,device='cuda'),idx,[4,4,4],1)
out=sp.SubMConv3d(16,16,3,padding=1).cuda()(value)
assert torch.isfinite(out.features).all()
torch.cuda.synchronize()
print('SAM sparse convolution CUDA OK')

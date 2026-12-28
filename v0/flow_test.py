from lib.flow import FlowEstimator
import torch
from PIL import Image
from torchvision.transforms.functional import to_tensor
model=FlowEstimator("SEA-RAFT/config/eval/spring-M.json","MemorySlices/Tartan-C-T-TSKH-kitti432x960-M")
frames=[to_tensor(Image.open(f"data/Vid2Sim/bell/data/a_2_{i}.png").convert('RGB')).cuda() for i in (0,1)]
with torch.no_grad():
    flow=model.compute_flow(*frames,return_numpy=False)
    assert flow.is_cuda and torch.isfinite(flow).all()
    print('flow',flow.shape)

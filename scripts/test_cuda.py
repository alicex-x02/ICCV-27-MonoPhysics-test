import sys
import torch

print(sys.version, torch.__version__, torch.version.cuda)
print("cuda available", torch.cuda.is_available())
assert torch.cuda.is_available()
print(torch.cuda.get_device_name(), torch.cuda.get_device_capability(), torch.cuda.get_arch_list())
assert torch.cuda.get_device_capability() == (12, 0) and "sm_120" in torch.cuda.get_arch_list()
a = torch.ones((2048, 2048), device="cuda")
b = a @ a
torch.cuda.synchronize()
assert (b == 2048).all().item()
print("PASS", b.device, b.shape, b[0,0].item(), "peak allocated bytes", torch.cuda.max_memory_allocated())

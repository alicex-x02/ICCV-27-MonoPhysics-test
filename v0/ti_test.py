import taichi as ti
ti.init(arch=ti.cuda, enable_fallback=False)
assert ti.cfg.arch == ti.cuda
x = ti.field(dtype=ti.f32,shape=128,needs_grad=True)
loss = ti.field(dtype=ti.f32,shape=(),needs_grad=True)
@ti.kernel
def square():
    for i in x:
        loss[None] += x[i]*x[i]
x.fill(3)
with ti.ad.Tape(loss):
    square()
ti.sync()
assert loss[None]==1152 and x.grad[0]==6
print('CUDA forward and backward OK',loss[None],x.grad[0])

import bpy, sys, os
from pathlib import Path
s = bpy.context.scene
mode = os.getenv("RENDER_DEVICE", "CUDA")
p = bpy.context.preferences.addons["cycles"].preferences
if mode == "CUDA":
    p.compute_device_type = mode
    p.refresh_devices()
    for d in p.devices:
        d.use = d.type == mode and "5090" in d.name
    assert any(d.use for d in p.devices)
s.render.engine = 'CYCLES'
s.cycles.device = 'GPU' if mode == 'CUDA' else 'CPU'
s.cycles.samples = 8
s.cycles.use_denoising = True
s.render.use_persistent_data = True
s.render.resolution_percentage = 100
s.render.image_settings.file_format = 'PNG'
folder = Path('/workspace/outputs/02_physics_trajectory') / sys.argv[-1]
folder.mkdir(exist_ok=True)
for f in range(s.frame_start,s.frame_end+1):
    s.frame_set(f)
    s.render.filepath = str(folder / f'frame_{f:06d}')
    bpy.ops.render.render(write_still=True)

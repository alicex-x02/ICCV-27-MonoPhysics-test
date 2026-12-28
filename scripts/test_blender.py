import sys
from pathlib import Path
import bpy

mode = sys.argv[-1]
out = Path('/workspace/outputs/01_videocos_demo/blender_smoke_test')
out.mkdir(exist_ok=True, parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
print('bpy', bpy.app.version_string, bpy.app.background, flush=True)
assert bpy.app.background
bpy.ops.mesh.primitive_cube_add()
bpy.ops.object.camera_add(location=(5,-6,4))
s.camera = bpy.context.object
s.camera.rotation_euler = (-s.camera.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.light_add(type='POINT', location=(3,-4,6))
bpy.context.object.data.energy = 1800
s.render.engine = 'CYCLES'
s.cycles.samples = 16
s.cycles.use_denoising = False
s.render.resolution_x, s.render.resolution_y = 512, 384
s.render.resolution_percentage = 100
s.cycles.device = 'CPU'
if mode != 'CPU':
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = mode
    prefs.refresh_devices()
    for d in prefs.devices:
        d.use = d.type == mode and '5090' in d.name
        print(d.name, d.type, d.use, flush=True)
    assert any(d.use for d in prefs.devices)
    s.cycles.device = 'GPU'
s.render.filepath = str(out / (mode+'.png'))
bpy.ops.wm.save_as_mainfile(filepath=str(out / (mode+'.blend')))
bpy.ops.render.render(write_still=True)
print('PASS', mode)

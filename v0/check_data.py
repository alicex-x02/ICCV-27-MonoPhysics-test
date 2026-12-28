from pathlib import Path
import json
import numpy as np
from PIL import Image
root=Path('data/Vid2Sim/bell')
for suffix in ('','_nvs'):
    meta=json.loads((root/f'transforms_train{suffix}.json').read_text())
    counts=[]
    for item in meta['frames']:
        cam=int(Path(item['file_path']).name.split('_')[1])
        assert np.isfinite(np.linalg.inv(item['transform_matrix'])).all()
        counts.append(sum((root/f'data/a_{cam}_{i}.png').exists() for i in range(24)))
    print('nvs' if suffix else 'train',len(counts),counts)
    if not suffix:
        assert meta['frames'][2]['file_path'].endswith('m_2_0')
        print('focal_px',224/np.tan(meta['camera_angle_x']/2))
sizes=[]
for i in range(24):
    with Image.open(root/f'data/a_2_{i}.png') as im:
        assert im.mode=='RGBA' and im.size==(448,448)
        sizes.append(int((np.asarray(im)[:,:,3]>127).sum()))
assert min(sizes)>0 and max(sizes)<448*448
print('cam02 mask pixels',sizes)
print((root/'gt_phys_params.yaml').read_text())

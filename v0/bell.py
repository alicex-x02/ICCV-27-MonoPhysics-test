"""Fetch just the ZIP directory and the contiguous bell entries using HTTP ranges."""
import subprocess, zipfile, tempfile, pathlib, re
url='https://drive.usercontent.google.com/download?id=1VOCkvOLDFmJW0Ma6tqwaXW6vSRxhxe49&export=download&confirm=t'
def fetch(start,end):
    with tempfile.TemporaryFile() as h:
        data=subprocess.check_output(['curl','--retry','4','-fsSL','-D','/dev/fd/'+str(h.fileno()),'-r',f'{start}-{end}',url],pass_fds=(h.fileno(),))
        h.seek(0)
        size=int(re.findall(rb'(?i)content-range: bytes '+f'{start}-{end}/'.encode()+rb'(\d+)',h.read())[-1])
        assert len(data)==end-start+1
        f.seek(start)
        f.write(data)
        return size
with tempfile.TemporaryFile() as f:
    n=fetch(0,99)
    fetch(n-8388608,n-1)
    with zipfile.ZipFile(f) as z:
        files=z.infolist()
        bell=[i for i in files if i.filename.startswith('bell/')]
        print(len(files),len(bell),flush=True)
        start=bell[0].header_offset
        end=next(i.header_offset for i in files if i.header_offset>bell[-1].header_offset)
        assert all(i in bell for i in files if start<=i.header_offset<end)
        for a in range(start,end,8388608):
            fetch(a,min(end,a+8388608)-1)
        for i in bell:
            assert '..' not in pathlib.Path(i.filename).parts
            z.extract(i,'data/Vid2Sim')
        print('CRC checked',start,end)

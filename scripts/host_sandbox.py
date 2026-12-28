"""Run on the Docker host with Python >= 3.9. No login or API calls."""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
repo = root / "third_party/VideoCoS"
os.environ["VIDEOCOS_BLENDER_DIR"] = str(root / "tools/blender/blender-4.5.14-linux-x64")
sys.path.insert(0, str(repo / "reasoning"))
from harness.session import BlenderSession, IMAGE

if not shutil.which("docker"):
    sys.exit("BLOCKED: Docker CLI unavailable")
subprocess.run(["docker", "image", "inspect", IMAGE], stdout=subprocess.DEVNULL, check=True)
src = repo / "demo/examples/T5/scn02900/scene.blend"
base = root / "outputs/01_videocos_demo/sandbox"
base.mkdir(exist_ok=True, parents=True)
work = Path(tempfile.mkdtemp(dir=base))
print(work, flush=True)
with BlenderSession(src, work, docker=True, cpus=8) as session:
    session.start()
    result = session.request("render", {"directory": "/work/frames", "samples": 32})
    print(result)
    if not result.get("ok") or result["written"] != 60:
        sys.exit("Render failed")
for n in range(1, 61):
    with (work / f"frames/frame_{n:06d}.png").open("rb") as f:
        assert f.read(8) == b"\x89PNG\r\n\x1a\n"
print("PASS", work)

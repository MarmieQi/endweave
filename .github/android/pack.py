import os
import shutil
import subprocess
from pathlib import Path

root, = Path("unpacked").iterdir()
pipeline, = (root / "endweave").glob("_pipeline*.so")
pipeline.unlink()
shutil.copyfile("build/_pipeline.so", root / "endweave/_pipeline.so")
metadata, = root.glob("*.dist-info/WHEEL")
abi = "cp" + "".join(os.environ["PYTHON_ANDROID"].split(".")[:2])
tag = f"{abi}-{abi}-android_{os.environ['API']}_arm64_v8a"
lines = [s for s in metadata.read_text().splitlines() if not s.startswith(("Tag:", "Root-Is-Purelib:")) and s]
metadata.write_text("\n".join([*lines, "Root-Is-Purelib: false", f"Tag: {tag}", ""]))
Path("dist").mkdir()
subprocess.run(["wheel", "pack", root, "-d", "dist"], check=True)

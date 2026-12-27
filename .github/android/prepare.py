import json
import os
import re
import shutil
import subprocess
from pathlib import Path

from packaging.utils import parse_wheel_filename


def fetch(url, sha, dest):
    subprocess.run(["curl", "-fsSL", "--retry", "3", url, "-o", dest], check=True)
    subprocess.run(["sha256sum", "-c", "-"], input=f"{sha}  {dest}\n", text=True, check=True)


release = json.loads(Path("release.json").read_text())
version = release["tag_name"].removeprefix("v")
assets = []
for asset in release["assets"]:
    name = asset["name"]
    if name.startswith("endstone_endweave-") and name.endswith(".whl"):
        _, ver, _, tags = parse_wheel_filename(name)
        if str(ver) == version and any(t.platform.startswith("manylinux") and
                                       t.platform.endswith("_x86_64") and t.abi == "abi3" for t in tags):
            assets.append(asset)
asset, = assets
fetch(asset["browser_download_url"], asset["digest"].removeprefix("sha256:"), asset["name"])
subprocess.run(["wheel", "unpack", asset["name"], "-d", "unpacked"], check=True)

cmake = Path("upstream/CMakeLists.txt").read_text()
bp = re.search(r'set\(BEDROCK_PROTOCOL_VERSION\s+"([^"]+)"', cmake)[1]
sha = re.search(r'FetchContent_Declare\(bedrock_protocol\s+URL\s+\S+\s+URL_HASH SHA256=([0-9a-f]{64})', cmake)[1]
fetch(f"https://github.com/EndstoneMC/bedrock-protocol/releases/download/v{bp}/bedrock-protocol-{bp}-src.zip",
      sha, "protocol.zip")
shutil.unpack_archive("protocol.zip", "protocol-src")
Path(f"protocol-src/bedrock-protocol-{bp}-src").rename("protocol")

py = os.environ["PYTHON_ANDROID"]
fetch(f"https://www.python.org/ftp/python/{py}/python-{py}-aarch64-linux-android.tar.gz",
      os.environ["PYTHON_SHA256"], "python.tgz")
subprocess.run(["tar", "xf", "python.tgz", "./prefix"], check=True)

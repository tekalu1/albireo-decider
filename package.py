"""Package only application binaries. Build-time Python only."""
import hashlib
import os
import subprocess
from pathlib import Path
import sys
import zipfile

src, out = map(Path, sys.argv[1:])
out.mkdir(exist_ok=True, parents=True)
win = sys.platform == "win32"
target = "windows-x64-vulkan" if win else "macos-arm64-metal"
files = [src / "llama-server"]
if win:
    files = [src / "llama-server.exe"]
    files += [src / (n + ".dll") for n in (
        "llama-server-impl", "llama-common", "llama", "mtmd",
        "ggml", "ggml-base", "ggml-vulkan")]
    cpus = sorted(src.glob("ggml-cpu-*.dll"))
    if not {"ggml-cpu-x64.dll", "ggml-cpu-haswell.dll", "ggml-cpu-icelake.dll"} <= {p.name for p in cpus}:
        raise RuntimeError("missing CPU variants")
    files += cpus
    vswhere = Path(os.environ["ProgramFiles(x86)"]) / "Microsoft Visual Studio/Installer/vswhere.exe"
    vs = subprocess.check_output([vswhere, "-latest", "-products", "*", "-requires",
                                  "Microsoft.VisualStudio.Component.VC.Tools.x86.x64",
                                  "-property", "installationPath", "-utf8"], encoding="utf8").strip()
    redist = max((Path(vs) / "VC/Redist/MSVC").glob("14.*/x64"),
                 key=lambda p: tuple(map(int, p.parent.name.split("."))))
    for dll in ("msvcp140.dll", "vcruntime140.dll", "vcruntime140_1.dll", "vcomp140.dll"):
        files.append(next(redist.glob("Microsoft.VC*.*/" + dll)))
dest = out / f"albireo-decider-{target}.zip"
with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for p in files:
        info = zipfile.ZipInfo(p.name)
        info.create_system = 3
        info.external_attr = 0o100755 << 16
        z.writestr(info, p.read_bytes(), zipfile.ZIP_DEFLATED, 9)
digest = hashlib.sha256(dest.read_bytes()).hexdigest()
dest.with_suffix(".zip.sha256").write_bytes(f"{digest}  {dest.name}\n".encode())
print(dest.name, dest.stat().st_size, digest)

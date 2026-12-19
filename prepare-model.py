"""Stage an existing Q4_K_M pair. Never overwrite an earlier split."""
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

splitter, body, image, dest = map(Path, sys.argv[1:])
dest.mkdir(parents=True, exist_ok=True)
prefix = dest / "pplx-decider-flash-v1.2-q4_k_m"
projector = dest / ("mmproj-" + prefix.name + ".gguf")
if list(dest.glob(prefix.name + "-*.gguf")) or projector.exists():
    raise FileExistsError("Choose a clean model destination")
subprocess.run([splitter, "--split", "--split-max-size", "1600M", body, prefix], check=True)
shutil.copyfile(image, projector)
parts = sorted(dest.glob(prefix.name + "-*.gguf"))
if not parts or any(p.stat().st_size >= 2_000_000_000 for p in parts + [projector]):
    raise ValueError("Check shard sizes")
lines = []
for path in parts + [projector]:
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    lines.append(f"{digest}  {path.name}\n")
    print(path.name, path.stat().st_size, digest)
(dest / "model.sha256").write_bytes("".join(lines).encode())

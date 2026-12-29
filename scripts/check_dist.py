"""Check the distributions for the current project version."""

import subprocess
import tarfile
import tempfile
import tomllib
import zipfile
from email import message_from_bytes
from pathlib import Path


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    project = tomllib.loads((root / "pyproject.toml").read_text())["project"]
    version = project["version"]
    base = f"pycalc-{version}"
    wheel = root / "dist" / f"{base}-py3-none-any.whl"
    with zipfile.ZipFile(wheel) as package:
        package.getinfo("pycalc/py.typed")
        metadata = message_from_bytes(package.read(f"{base}.dist-info/METADATA"))
    with tarfile.open(root / "dist" / f"{base}.tar.gz") as archive:
        archive.getmember(f"{base}/src/pycalc/py.typed")
        archive.getmember(f"{base}/LICENSE")
    if metadata["Name"] != "pycalc" or metadata["Version"] != version:
        raise SystemExit("Unexpected wheel metadata")
    with tempfile.TemporaryDirectory() as directory:
        command = ["uv", "run", "--isolated", "--with", str(wheel), "pycalc"]
        for arg, expected in [("--version", f"pycalc {version}"), ("2^3", "8")]:
            result = subprocess.check_output([*command, arg], cwd=directory, text=True)
            if result.strip() != expected:
                raise SystemExit(f"Unexpected CLI result for {arg!r}: {result!r}")


if __name__ == "__main__":
    main()

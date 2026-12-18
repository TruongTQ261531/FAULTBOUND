"""Acquire only the 22 files listed at the frozen commits, outside the checkout."""

import sys, hashlib, json, subprocess
from pathlib import Path


def fetch(folder):
    folder = Path(folder).resolve()
    if folder.is_relative_to(Path.cwd()):
        raise ValueError("choose private storage outside the repository")
    files = json.loads(Path("results/F04_B/inputs.lock.json").read_text())
    for name, record in files.items():
        dest = (folder / name).resolve()
        if not dest.is_relative_to(folder):
            raise ValueError(name)
        buf = (
            dest.read_bytes()
            if dest.exists()
            else subprocess.check_output(
                [
                    "curl",
                    "-fsSL",
                    "--proto",
                    "=https",
                    "--max-time",
                    "90",
                    record["url"],
                ]
            )
        )
        if hashlib.sha256(buf).hexdigest() != record["sha256"]:
            raise ValueError(name + " checksum")
        if not dest.exists():
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open("xb") as f:
                f.write(buf)
        print(name, "OK")


if __name__ == "__main__":
    fetch(sys.argv[1])

"""Verify the delivery package independently of the frozen engine."""
from pathlib import Path
import os
from load_runtime import read_blob

PIN = "d9cfcdd63682da7e80f474cb0c1ebdd9402d1ff8"
if __name__ == "__main__":
    modules = read_blob(os.environ["STORAGE_REPOSITORY"],os.environ["STORAGE_TOKEN"],PIN)
    if set(modules) != {"boundary.py","delivery.py","stage.py","live.py","local_archive.py","private_transfer.py"}:
        raise ValueError("Unexpected transport package")
    output = Path(".delivery")
    output.mkdir(mode=0o700)
    for name, source in modules.items():
        (output / name).write_bytes(source.encode())

"""Install and verify the pinned runtime in an ephemeral Actions checkout."""

import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import urllib.request


def read_blob(repo, token, oid):
    if not re.fullmatch(r"[0-9a-f]{40}", oid):
        raise ValueError("Invalid runtime object ID")
    request = urllib.request.Request(
        f"https://api.github.com/repos/{repo}/git/blobs/{oid}",
        headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
    )
    with urllib.request.urlopen(request, timeout=45) as response:
        obj = json.load(response)
    data = base64.b64decode(obj["content"])
    header = f"blob {len(data)}\0".encode()
    if obj["sha"] != oid or hashlib.sha1(header + data).hexdigest() != oid:
        raise ValueError("Runtime object verification failed")
    return json.loads(data)


def install(root, load):
    pin = json.loads((root / "engine-release.json").read_bytes())
    manifest = load(pin["manifest"])
    ref = json.loads((root / "config.json").read_bytes())["engine_ref"]
    if manifest["schema"] != 1 or manifest["engine_ref"] != pin["engine_ref"] or ref != pin["engine_ref"]:
        raise ValueError("Runtime release mismatch")
    modules = load(manifest["modules"])
    directory = root / "music"
    hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in directory.glob("*.py")}
    for name, source in modules.items():
        if not re.fullmatch(r"[a-z_][a-z_0-9]*\.py", name):
            raise ValueError("Invalid runtime filename")
        hashes[name] = hashlib.sha256(source.encode()).hexdigest()
    digest = hashlib.sha256(json.dumps(hashes, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    if digest != manifest["engine_sha256"]:
        raise ValueError("Runtime fingerprint mismatch")
    for name, source in modules.items():
        (directory / name).write_bytes(source.encode())
    print(f"Verified {ref} runtime {digest}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    repository = os.environ["STORAGE_REPOSITORY"]
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", repository):
        raise ValueError("Invalid storage repository")
    install(args.root, lambda oid: read_blob(repository, os.environ["STORAGE_TOKEN"], oid))

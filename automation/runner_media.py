"""Keep verified media outside disposable runner workspaces."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile

def index(folder):
    result = {}
    for path in folder.rglob("*"):
        if path.is_symlink():
            raise ValueError("Unexpected link")
        if path.is_file():
            with path.open("rb") as stream:
                digest = hashlib.sha256()
                for chunk in iter(lambda: stream.read(1048576), b""):
                    digest.update(chunk)
            result[str(path.relative_to(folder))] = digest.hexdigest()
    if "episode.mp4" not in result:
        raise ValueError("Missing episode")
    return result

def media(mode, key, folder):
    if not re.fullmatch(r"(video-review-\d+-\d+|what10things-popup-book-\d+-\d+)", key):
        raise ValueError("Invalid run key")
    os.umask(0o077)
    base = Path.home() / "actions-archive" / "what10things" / "verified"
    base.mkdir(parents=True, exist_ok=True, mode=0o700)
    target = base / key
    if mode == "save":
        if shutil.disk_usage(base).free < 16_000_000_000:
            raise OSError("Runner disk reserve reached")
        hashes = index(folder)
        with tempfile.TemporaryDirectory(dir=base) as temp:
            staging = Path(temp) / "staging"
            shutil.copytree(folder, staging / "media")
            if index(staging / "media") != hashes:
                raise ValueError("Copy mismatch")
            (staging / "manifest.json").write_text(json.dumps(hashes))
            staging.rename(target)
    elif mode == "restore":
        hit = target.exists()
        if hit:
            hashes = json.loads((target / "manifest.json").read_text())
            if index(target / "media") != hashes:
                raise ValueError("Local copy failed validation")
            shutil.copytree(target / "media", folder, dirs_exist_ok=True)
            if index(folder) != hashes:
                raise ValueError("Restored files differ")
        with open(os.environ["GITHUB_OUTPUT"], "a") as out:
            print("hit=" + str(hit).lower(), file=out)
    else:
        raise ValueError(mode)

if __name__ == "__main__":
    media(sys.argv[1], sys.argv[2], Path(sys.argv[3]))

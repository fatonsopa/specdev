"""Create or refresh the skill's .venv from the lock file, then optionally run a bundled script in it.

    python3 scripts/bootstrap.py                         create or refresh .venv, run nothing
    python3 scripts/bootstrap.py scripts/<name>.py [ARGS...]  the same, then run scripts/<name>.py with .venv's Python

It uses uv when uv is on PATH, else the standard venv module and pip. A .venv whose lock stamp matches the
lock file is left as it is, so a later call costs one hash. A .venv that is a link with no stamp, such as the
installer's shared environment, is left as it is too; any other .venv without a stamp is rebuilt in place.
"""
import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCK = ROOT / "scripts" / "requirements-lock.txt"
VENV = ROOT / ".venv"
PYTHON = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
STAMP = VENV / ".specdev-lock-sha256"


def lock_digest():
    return hashlib.sha256(LOCK.read_bytes()).hexdigest()


def current():
    if not PYTHON.exists():
        return False
    if not STAMP.exists():
        return VENV.is_symlink()
    return STAMP.read_text().strip() == lock_digest()


def build():
    uv = shutil.which("uv")
    if uv:
        subprocess.run([uv, "venv", "--quiet", "--allow-existing", "--python", ">=3.11", str(VENV)], check=True)
        subprocess.run([uv, "pip", "install", "--quiet", "--python", str(PYTHON), "-r", str(LOCK)], check=True)
    else:
        if sys.version_info < (3, 11):
            sys.exit("specdev needs Python 3.11 or later, or uv on PATH; found Python %d.%d" % sys.version_info[:2])
        try:
            subprocess.run([sys.executable, "-m", "venv", "--clear", str(VENV)], check=True)
            subprocess.run([str(PYTHON), "-m", "pip", "install", "--quiet", "--disable-pip-version-check", "-r", str(LOCK)], check=True)
        except subprocess.CalledProcessError:
            sys.exit("specdev could not create .venv with this Python's venv and pip; install uv (https://docs.astral.sh/uv/) or your system's python3-venv package, then run this command again")
    STAMP.write_text(lock_digest() + "\n")


def main(argv):
    if not current():
        build()
    if argv:
        os.execv(str(PYTHON), [str(PYTHON)] + argv)


if __name__ == "__main__":
    main(sys.argv[1:])

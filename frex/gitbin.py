"""The git binary to run: on macOS the real one, not the /usr/bin/git xcrun shim."""

import os
import shutil
import subprocess
import sys


def _real_git() -> str:
    # /usr/bin/git on macOS is an xcrun shim that adds ~25-35 ms to every call.
    # Only when it's the git your PATH finds: a Homebrew or other git ahead of
    # it is the one you chose, and runs as is.
    if sys.platform == "darwin" and shutil.which("git") == "/usr/bin/git":
        try:
            p = subprocess.run(["xcrun", "-f", "git"], capture_output=True, text=True, timeout=5).stdout.strip()
            if p and os.access(p, os.X_OK):
                return p
        except (OSError, subprocess.TimeoutExpired):
            pass
    return "git"


GIT = _real_git()

# frex only reads the repo; don't take .git/index.lock and break a commit running beside it.
os.environ["GIT_OPTIONAL_LOCKS"] = "0"

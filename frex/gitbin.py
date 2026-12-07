"""The git binary to run: on macOS the real one, not the /usr/bin/git xcrun shim."""

import os
import subprocess
import sys


def _real_git():
    # /usr/bin/git on macOS is an xcrun shim that adds ~25-35 ms to every call.
    if sys.platform == "darwin":
        try:
            p = subprocess.run(["xcrun", "-f", "git"], capture_output=True, text=True, timeout=5).stdout.strip()
            if p and os.access(p, os.X_OK):
                return p
        except (OSError, subprocess.TimeoutExpired):
            pass
    return "git"


GIT = _real_git()

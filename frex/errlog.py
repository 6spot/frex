"""Keep background threads' crashes off the screen.

A thread that dies prints its traceback to stderr, which is the pane: the
text lands on top of the tree or the viewer, and curses, which doesn't know,
never paints over it (issue #6). Log it to a file instead.
"""

import os
import threading
import time
import traceback

LIMIT = 256 * 1024  # start the log afresh past this size


def log_path() -> str:
    base = os.environ.get("XDG_STATE_HOME") or os.path.expanduser("~/.local/state")
    return os.path.join(base, "frex", "errors.log")


def log(who: str, text: str):
    path = log_path()
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        mode = "w" if os.path.exists(path) and os.path.getsize(path) > LIMIT else "a"
        with open(path, mode) as f:
            f.write(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} {who} (pid {os.getpid()})\n{text}\n")
    except OSError:
        pass


def install(who: str):
    """Send uncaught exceptions in threads to the log, never to the terminal."""
    def hook(args: "threading.ExceptHookArgs"):
        if args.exc_type is SystemExit:
            return
        name = args.thread.name if args.thread else "thread"
        log(f"{who}, {name}", "".join(traceback.format_exception(args.exc_type, args.exc_value,
                                                                  args.exc_traceback)))
    threading.excepthook = hook

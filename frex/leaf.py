"""Leaf (https://leaf.dipxsy.app) integration for frex.

Kept in its own module so upstream frex updates merge cleanly: keys.py,
tree.py and viewer.py only call into this module via minimal hooks.
"""
import json
import os
import shutil
import subprocess
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tree import App as TreeApp
    from tree import Row, Status
    from viewer import App as ViewerApp
    from viewer import Doc

VIEWER_LABEL = "Viewer"
LEAF_HEIGHT_PCT = 65  # matches tree.py's VIEWER_HEIGHT

TREE_KEYS = [
    ("leaf_open", "L", "open in Leaf"),
    ("leaf_review", "R", "review changes in Leaf"),
    ("leaf_plan", "P", "review Markdown plan in Leaf"),
]

VIEWER_KEYS = [
    ("leaf_open", "L", "open in Leaf"),
]

BOARD_EXTS = {".excalidraw"}
MARKDOWN_EXTS = {".md", ".markdown", ".mdx"}
MODEL_EXTS = {".glb", ".gltf", ".obj", ".stl", ".fbx", ".usdz"}
AUDIO_EXTS = {".mp3", ".wav", ".flac", ".m4a", ".ogg", ".aac", ".opus"}
DOC_EXTS = {".pdf", ".epub", ".docx", ".pptx", ".xlsx", ".xls", ".ods", ".csv", ".tsv"}

# Formats frex's viewer does not render natively; Enter routes these to Leaf.
AUTO_EXTS = DOC_EXTS | BOARD_EXTS | AUDIO_EXTS | MODEL_EXTS

FALLBACK_BINS = (
    "/opt/homebrew/bin/leaf",
    "/usr/local/bin/leaf",
    os.path.expanduser("~/.cargo/bin/leaf"),
    os.path.expanduser("~/.local/bin/leaf"),
)


def find_bin() -> "str | None":
    """Return the path to the `leaf` executable, or None if unavailable."""
    env_bin = os.environ.get("FREX_LEAF_BIN")
    if env_bin and os.access(env_bin, os.X_OK):
        return env_bin
    found = shutil.which("leaf")
    if found:
        return found
    for candidate in FALLBACK_BINS:
        if os.access(candidate, os.X_OK):
            return candidate
    return None


def auto_enabled() -> bool:
    """Whether Enter on rich/binary formats automatically routes to Leaf."""
    return os.environ.get("FREX_LEAF_AUTO", "1").lower() not in ("0", "false", "no", "off")


def should_open(path: "str | None", bin_path: "str | None" = None) -> bool:
    """True when `path` should automatically open in Leaf instead of frex's viewer."""
    if not path or not auto_enabled():
        return False
    ext = os.path.splitext(path)[1].lower()
    if ext not in AUTO_EXTS:
        return False
    return (bin_path if bin_path is not None else find_bin()) is not None


def open_argv(path: str, bin_path: "str | None" = None) -> "tuple[list[str], str]":
    """Build (argv, pane_label) to open `path` in Leaf."""
    exe = bin_path or find_bin() or "leaf"
    ext = os.path.splitext(path)[1].lower()
    label = os.path.basename(path) or "leaf"
    if ext in BOARD_EXTS:
        return [exe, "board", path], label
    if ext in MODEL_EXTS:
        return [exe, "open", "--model", path], label
    return [exe, "open", path], label


def review_argv(
    row: "Row | None" = None,
    branch_mode: bool = False,
    base: "str | None" = None,
    changed: bool = False,
    reply_to: "str | None" = None,
    bin_path: "str | None" = None,
) -> "tuple[list[str], str]":
    """Build (argv, pane_label) for `leaf review`."""
    exe = bin_path or find_bin() or "leaf"
    cmd = [exe, "review"]
    if reply_to:
        cmd += ["--reply-to", reply_to]
    if branch_mode:
        if base:
            cmd += ["--base", base]
        else:
            cmd += ["--branch"]
        return cmd, "review:branch"
    if row is not None and not getattr(row, "is_dir", False) and changed:
        cmd.append(row.rel)
        return cmd, f"review:{os.path.basename(row.rel)}"
    return cmd, "review"


def plan_argv(path: str, reply_to: "str | None" = None, bin_path: "str | None" = None) -> "tuple[list[str], str]":
    """Build (argv, pane_label) for `leaf plan`."""
    exe = bin_path or find_bin() or "leaf"
    cmd = [exe, "plan"]
    if reply_to:
        cmd += ["--reply-to", reply_to]
    cmd.append(path)
    return cmd, f"plan:{os.path.basename(path)}"


def list_blocks(rex_bin: str) -> list:
    """Return the list of Rex blocks, or an empty list on error."""
    try:
        r = subprocess.run([rex_bin, "block", "ls", "--json"], capture_output=True, timeout=5)
        data = json.loads(r.stdout)
    except (OSError, subprocess.SubprocessError, ValueError):
        return []
    return data.get("blocks", []) if isinstance(data, dict) else data


def pick_placement(
    blocks: list,
    me: "str | None" = None,
    anchor: "str | None" = None,
    viewer: "str | None" = None,
) -> "list[list[str]]":
    """Return ordered `rex run` split flag lists that keep the tree + agent layout intact.

    Preference order in the current Rex tab:
      1. right of the Viewer pane (top-right area, above the agent terminal)
      2. above the followed terminal anchor (same slot Viewer uses)
      3. right of `me` (fallback when only the tree pane exists)
    """
    ref = me or viewer or anchor
    win = next((b.get("window_id") for b in blocks if b.get("block_id") == ref), None)
    here = [
        b for b in blocks
        if (win is None or b.get("window_id") == win) and b.get("placement", "placed") == "placed"
    ]
    here_ids = {b["block_id"] for b in here if "block_id" in b}
    if viewer is None:
        viewer = next((b["block_id"] for b in here if b.get("label") == VIEWER_LABEL), None)

    places = []
    if viewer and viewer in here_ids:
        places.append(["-b", viewer, "--split", "right", "--ratio", "55"])
    if anchor and anchor in here_ids:
        places.append(["-b", anchor, "--split", "above", "--ratio", str(LEAF_HEIGHT_PCT)])
    if me and me in here_ids and me != viewer:
        places.append(["-b", me, "--split", "right", "--ratio", "70"])
    return places


def launch(
    argv: list,
    label: str,
    cwd: "str | None" = None,
    anchor: "str | None" = None,
    me: "str | None" = None,
    viewer: "str | None" = None,
    rex_bin: "str | None" = None,
) -> "str | None":
    """Open `argv` in a new Rex pane placed cleanly beside Viewer or above the anchor."""
    rex = rex_bin or shutil.which("rex")
    if not rex or not (me or anchor or viewer):
        return "not running inside Rex"
    blocks = list_blocks(rex)
    places = pick_placement(blocks, me=me, anchor=anchor, viewer=viewer)
    err = "nowhere to place the Leaf pane"
    for opts in places:
        cmd = [rex, "run", "--json", "--label", label]
        if cwd:
            cmd += ["-c", cwd]
        cmd += [*opts, "--", *argv]
        try:
            r = subprocess.run(cmd, capture_output=True, timeout=10)
        except (OSError, subprocess.SubprocessError) as exc:
            err = str(exc)
            continue
        if r.returncode == 0:
            return None
        err = r.stderr.decode(errors="replace").strip() or "rex run failed"
    return err


def open_row(app: "TreeApp", row: "Row | None") -> bool:
    """Open `row` from the tree in Leaf and report status on `app`."""
    if not row or row.is_dir or row.deleted:
        app.say("select a file to open in Leaf")
        return True
    exe = find_bin()
    if not exe:
        app.say("leaf is not installed")
        return True
    argv, label = open_argv(row.path, bin_path=exe)
    err = launch(argv, label, cwd=app.tree.root, anchor=app.viewer.anchor, me=app.viewer.me)
    app.say(err or f"opened {os.path.basename(row.path)} in Leaf")
    return True


def _has_reviewable_changes(status: "Status") -> bool:
    entries = list(getattr(status, "files", {}).values()) + list(getattr(status, "dirs", {}).values())
    return any(xy != "!!" for _, xy in entries)


def handle_tree(app: "TreeApp", act: str, row: "Row | None") -> bool:
    """Handle Leaf actions dispatched from frex/tree.py. Return True if handled."""
    if act == "leaf_open":
        return open_row(app, row)
    if act == "leaf_review":
        exe = find_bin()
        if not exe:
            app.say("leaf is not installed")
            return True
        st = app.tree.status
        if not getattr(st, "is_repo", False):
            app.say("not a git repository")
            return True
        if not _has_reviewable_changes(st):
            app.say("no changes to review")
            return True
        changed = False
        if row and not row.is_dir:
            kind, xy = st.of(row.rel, False)
            changed = kind is not None and xy != "!!"
        argv, label = review_argv(
            row=row,
            branch_mode=app.tree.branch_mode,
            base=st.base,
            changed=changed,
            reply_to=app.viewer.anchor,
            bin_path=exe,
        )
        err = launch(argv, label, cwd=app.tree.root, anchor=app.viewer.anchor, me=app.viewer.me)
        app.say(err or f"opened {label} in Leaf")
        return True
    if act == "leaf_plan":
        if not row or row.is_dir or row.deleted or os.path.splitext(row.path)[1].lower() not in MARKDOWN_EXTS:
            app.say("select a Markdown file for Leaf plan review")
            return True
        exe = find_bin()
        if not exe:
            app.say("leaf is not installed")
            return True
        argv, label = plan_argv(row.path, reply_to=app.viewer.anchor, bin_path=exe)
        err = launch(argv, label, cwd=app.tree.root, anchor=app.viewer.anchor, me=app.viewer.me)
        app.say(err or f"opened {os.path.basename(row.path)} in Leaf plan")
        return True
    return False


def handle_viewer(viewer_app: "ViewerApp", act: str, doc: "Doc | None") -> bool:
    """Handle Leaf actions dispatched from frex/viewer.py. Return True if handled."""
    if act != "leaf_open":
        return False
    if doc is None:
        return True
    exe = find_bin()
    if not exe:
        viewer_app.say("leaf is not installed")
        return True
    argv, label = open_argv(doc.path, bin_path=exe)
    err = launch(argv, label, cwd=doc.cwd, viewer=os.environ.get("REX_BLOCK"))
    viewer_app.say(err or f"Opening {doc.name} in Leaf")
    return True

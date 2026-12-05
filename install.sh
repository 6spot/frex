#!/bin/sh
# Install or update frex, a project tree, viewer and editor for Rex.
#
#   curl -fsSL https://raw.githubusercontent.com/antonarhipov/frex/main/install.sh | sh
#
# or, from a checkout:  ./install.sh
#
# What it does, and nothing else:
#   1. gets the code: the checkout it runs from, or a clone in $FREX_HOME
#      (default ~/.local/share/frex), updated if it's already there
#   2. makes a Python venv there with Pygments, for syntax highlighting
#      (skip with FREX_NO_PYGMENTS=1; frex works without it)
#   3. writes frex.lua next to Rex's init.lua, a loader for the checkout
#   4. adds require("frex").setup{} to init.lua, once, between marker lines
#   5. reloads the Rex config
# Run it again to update. uninstall.sh undoes steps 3 and 4.
set -eu

REPO=${FREX_REPO:-https://github.com/antonarhipov/frex.git}
CONFIG_DIR=${XDG_CONFIG_HOME:-$HOME/.config}/rex
INIT=$CONFIG_DIR/init.lua
LOADER=$CONFIG_DIR/frex.lua

say() { printf '%s\n' "frex: $*"; }
die() { printf '%s\n' "frex: $*" >&2; exit 1; }

command -v python3 >/dev/null 2>&1 || die "python3 is needed"
python3 -c 'import sys; sys.exit(sys.version_info < (3, 8))' || die "python3 3.8 or newer is needed"
command -v git >/dev/null 2>&1 || die "git is needed"
command -v rex >/dev/null 2>&1 || say "warning: rex isn't on PATH; frex runs inside Rex (https://www.superlogical.com/rex)"

# 1. the code
# Run as a file (./install.sh), $0 is its path. Piped into sh, it's just "sh".
here=
case $0 in
    *install.sh) [ -f "$0" ] && here=$(cd "$(dirname "$0")" && pwd) ;;
esac
if [ -n "$here" ] && [ -f "$here/lua/frex.lua" ] && [ -f "$here/frex/tree.py" ]; then
    ROOT=$here
    say "using the checkout in $ROOT"
else
    ROOT=${FREX_HOME:-$HOME/.local/share/frex}
    if [ -d "$ROOT/.git" ]; then
        say "updating $ROOT"
        git -C "$ROOT" pull --ff-only --quiet
    else
        say "cloning into $ROOT"
        mkdir -p "$(dirname "$ROOT")"
        git clone --quiet --depth 1 "$REPO" "$ROOT"
    fi
fi

# 2. Pygments
if [ "${FREX_NO_PYGMENTS:-}" = 1 ]; then
    say "skipping Pygments (no syntax highlighting)"
elif [ -x "$ROOT/.venv/bin/python" ] && "$ROOT/.venv/bin/python" -c 'import pygments' 2>/dev/null; then
    "$ROOT/.venv/bin/python" -m pip install --quiet --disable-pip-version-check --upgrade pygments 2>/dev/null || true
else
    say "installing Pygments into $ROOT/.venv"
    if ! { python3 -m venv "$ROOT/.venv" && "$ROOT/.venv/bin/python" -m pip install --quiet --disable-pip-version-check pygments; }; then
        say "warning: couldn't install Pygments; frex works without it, minus highlighting"
    fi
fi

# 3. the loader next to init.lua
mkdir -p "$CONFIG_DIR"
if [ -e "$LOADER" ] || [ -L "$LOADER" ]; then
    if ! grep -q 'installed by frex' "$LOADER" 2>/dev/null; then
        mv "$LOADER" "$LOADER.bak"
        say "moved your own frex.lua to frex.lua.bak"
    fi
fi
lua_root=$(printf '%s' "$ROOT" | sed 's/\\/\\\\/g; s/"/\\"/g')
cat > "$LOADER" <<EOF
-- installed by frex (https://github.com/antonarhipov/frex); install.sh rewrites it
local root = "$lua_root"
local frex = dofile(root .. "/lua/frex.lua")
frex.root = root
return frex
EOF

# 4. init.lua
if [ -f "$INIT" ] && grep -q 'require("frex")' "$INIT"; then
    say "init.lua already loads frex"
else
    [ -f "$INIT" ] && cp "$INIT" "$INIT.bak-frex"
    cat >> "$INIT" <<'EOF'

-- >>> frex: project tree and editor (Cmd+Shift+E). Options: see lua/frex.lua
require("frex").setup{
  -- width = 0.25,           -- share of the tab the tree opens at
  -- key = "cmd+shift+e",    -- open / focus / close the tree
}
-- <<< frex
EOF
    say "added frex to $INIT"
fi

# 5. reload
if command -v rex >/dev/null 2>&1 && rex config reload >/dev/null 2>&1; then
    say "Rex config reloaded"
else
    say "reload the Rex config (rex config reload) or restart Rex"
fi
say "done. Press Cmd+Shift+E in a Rex terminal."

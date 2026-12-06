#!/bin/sh
# Remove frex from the Rex config: the frex.lua loader and the block install.sh
# added to init.lua. With --purge, also delete the clone in $FREX_HOME.
set -eu

CONFIG_DIR=${XDG_CONFIG_HOME:-$HOME/.config}/rex
INIT=$CONFIG_DIR/init.lua
LOADER=$CONFIG_DIR/frex.lua
ROOT=${FREX_HOME:-$HOME/.local/share/frex}

say() { printf '%s\n' "frex: $*"; }

if grep -q 'installed by frex' "$LOADER" 2>/dev/null; then
    rm -f "$LOADER"
    say "removed $LOADER"
fi

if [ -f "$INIT" ] && grep -q '^-- >>> frex' "$INIT"; then
    cp "$INIT" "$INIT.bak-frex"
    # Drop the marked block and the blank line before it.
    awk '
        /^-- >>> frex/ { skip = 1; if (blank) blank = 0; next }
        /^-- <<< frex/ { skip = 0; next }
        skip { next }
        { if (blank) print ""; blank = 0 }
        /^$/ { blank = 1; next }
        { print }
    ' "$INIT.bak-frex" > "$INIT"
    say "removed frex from $INIT (backup: init.lua.bak-frex)"
elif [ -f "$INIT" ] && grep -q 'require("frex")' "$INIT"; then
    say "init.lua still has require(\"frex\") outside the frex markers; remove it by hand"
fi

STATE=${XDG_STATE_HOME:-$HOME/.local/state}/frex
if [ "${1:-}" = "--purge" ]; then
    if [ -d "$ROOT" ]; then rm -rf "$ROOT"; say "deleted $ROOT"; fi
    if [ -d "$STATE" ]; then rm -rf "$STATE"; say "deleted your frex settings in $STATE"; fi
fi

if command -v rex >/dev/null 2>&1 && rex config reload >/dev/null 2>&1; then
    say "Rex config reloaded"
fi
say "done. Close any open Files and Viewer panes."

-- frex: an IntelliJ-style project tree, viewer and editor for Rex.
-- https://github.com/antonarhipov/frex
--
-- install.sh puts a small frex.lua next to init.lua that loads this file and
-- sets M.root to the checkout. Then, in init.lua:
--
--   require("frex").setup{}
--
-- Options (all optional):
--   key           "cmd+shift+e"     open / focus / close the tree
--   find_key      "cmd+shift+o"     Go to File: fuzzy-find a file by path
--   width         0.25              share of the tab the first tree opens at; after
--                                   that a tree opens as wide as you last made one
--   step          0.05              how much the resize keys change it
--   min_width     0.10, max_width 0.60
--   narrower_key  "ctrl+cmd+left",  wider_key "ctrl+cmd+right"
--   editor_keys   true              pass Cmd+S, Cmd+Z, Shift+Cmd+Z to the viewer
--   icons         true              file type icons (Nerd Font glyphs)
--   external_editor false           e and Enter open your $EDITOR instead of the built-in editor
--   find_ignored  {}                folders, relative to the project, whose ignored files
--                                   Go to File lists too, e.g. { "notes" }
--   python        "python3"         the interpreter that runs the tree
--   script        <root>/frex/tree.py
-- Set a key to false to leave it unbound.
--
-- The frex_tree action opens a tree pane on the left of the current tab (or
-- the right, if you moved the last one there with Move Pane),
-- focuses it if it is open but not focused, and closes it if it is focused.
-- The tree follows the directory of the terminal it was opened from.

local M = {}

-- The checkout this file lives in. install.sh's loader sets it; otherwise
-- it's worked out from this file's own path.
M.root = nil

local function default_root()
  local src = debug and debug.getinfo and debug.getinfo(1, "S").source or ""
  local dir = src:match("^@?(.*)/lua/[^/]*$")
  return dir
end

local TERMINAL = "com.superlogical.terminal"
local LABEL = "Files"
local VIEWER = "Viewer"

local function block_info(block_id)
  local res = rex.session.list_blocks{}
  for _, b in ipairs(res and res.blocks or {}) do
    if b.block_id == block_id then return b end
  end
end

local function is_leaf_pane(block_id)
  local p = rex.block.call(TERMINAL, "process", { block_id = block_id })
  return p and p.foreground and p.foreground.name == "leaf"
end

-- The terminal the tree should follow: the focused one, unless focus is on
-- frex's own panes, in which case another terminal in the same tab.
local function terminal_in(window_id, preferred)
  local res = rex.session.list_blocks{}
  local fallback
  for _, b in ipairs(res and res.blocks or {}) do
    if b.window_id == window_id and b.placement == "placed"
       and b.label ~= LABEL and b.label ~= VIEWER
       and b.creator_name == TERMINAL
       and not is_leaf_pane(b.block_id) then
      if b.block_id == preferred then return b.block_id end
      fallback = fallback or b.block_id
    end
  end
  return fallback
end

local function tree_in(window_id)
  local res = rex.session.list_blocks{}
  for _, b in ipairs(res and res.blocks or {}) do
    if b.window_id == window_id and b.label == LABEL and b.placement == "placed" then
      return b.block_id
    end
  end
end

-- The root of the tab's tiled layout, so the tree spans the whole tab height.
local function layout_root(window_id, fallback)
  local view = rex.session.view{}
  for _, w in ipairs(view and view.windows or {}) do
    if w.window_id == window_id then
      for _, layer in ipairs(w.layers or {}) do
        if layer.kind == "tiled" and layer.layout then
          local l = layer.layout
          return (l.split and l.split.split_id) or l.block_id or fallback
        end
      end
    end
  end
  return fallback
end

local function cwd_of(block_id)
  local p = rex.block.call(TERMINAL, "process", { block_id = block_id })
  if p and p.foreground and p.foreground.cwd then return p.foreground.cwd end
  if p and p.ancestors and p.ancestors[1] then return p.ancestors[1].cwd end
  -- With no process cwd, let Rex choose the pane cwd and tree.py discover it.
  return nil
end

-- The split with the tree on one side, found in the tab's layout, and which side.
local function tree_split(node, tree)
  if not node or not node.split then return nil end
  local s = node.split
  if s.direction == "horizontal" then
    if s.before and s.before.block_id == tree then return s, "left" end
    if s.after and s.after.block_id == tree then return s, "right" end
  end
  local f, side = tree_split(s.before, tree)
  if f then return f, side end
  return tree_split(s.after, tree)
end

-- The side the last tree was on: the tree saves it when you move it (Move Pane).
local function saved_side()
  local base = os.getenv("XDG_STATE_HOME") or ((os.getenv("HOME") or "") .. "/.local/state")
  local f = io.open(base .. "/frex/settings.json", "r")
  if not f then return "left" end
  local text = f:read("*a") or ""
  f:close()
  return text:match('"tree_side"%s*:%s*"right"') and "right" or "left"
end

local function first_block(node)
  if node.block_id then return node.block_id end
  return first_block(node.split.before)
end

local function resize_tree(ctx, delta, opts)
  local focused = ctx.block_id and block_info(ctx.block_id)
  if not focused then return end
  local tree = tree_in(focused.window_id)
  if not tree then return { error = "no file tree in this tab" } end
  local view = rex.session.view{}
  for _, w in ipairs(view and view.windows or {}) do
    if w.window_id == focused.window_id then
      for _, layer in ipairs(w.layers or {}) do
        local s, side
        if layer.kind == "tiled" then s, side = tree_split(layer.layout, tree) end
        if s then
          local share = side == "left" and (s.ratio or 0.25) or 1 - (s.ratio or 0.75)
          local ratio = math.max(opts.min_width or 0.10,
                        math.min(opts.max_width or 0.60, share + delta))
          local _, err = rex.session.resize_pane{
            direction = "horizontal",
            before_block_id = side == "left" and tree or first_block(s.before),
            after_block_id = side == "left" and first_block(s.after) or tree,
            ratio = side == "left" and ratio or 1 - ratio,
          }
          if err then error(err, 0) end
          return { ratio = ratio }
        end
      end
    end
  end
end

function M.setup(opts)
  opts = opts or {}
  local root = M.root or default_root()
  local script = opts.script or (root and root .. "/frex/tree.py")
  assert(script, "frex.setup: can't find tree.py; pass script = \"/path/to/frex/tree.py\"")
  local python = opts.python or "python3"

  -- A new tree on the left of the tab, or the right if the last one was moved
  -- there. With only frex panes left in the tab,
  -- it goes next to the viewer and follows nothing. `extra` adds arguments.
  local function open_tree(focused, extra)
    local win = focused.window_id
    local anchor = terminal_in(win, focused.block_id)
    local cwd = cwd_of(anchor or focused.block_id)
    -- frex reads these from its environment; env sets them for the tree,
    -- and the tree passes them on to the viewer.
    local command = { "env" }
    if opts.icons == false then command[#command + 1] = "FREX_ICONS=0" end
    if opts.external_editor then command[#command + 1] = "FREX_EXTERNAL_EDITOR=1" end
    local find_ignored = opts.find_ignored
    if type(find_ignored) == "string" then find_ignored = { find_ignored } end
    if type(find_ignored) == "table" and #find_ignored > 0 then
      command[#command + 1] = "FREX_FIND_IGNORED=" .. table.concat(find_ignored, ":")
    end
    local home = os.getenv("HOME")
    if not opts.script and home and root == home .. "/.local/share/frex" then
      -- Rex evaluates this config on the client but runs the command on the
      -- pane host. Resolve the standard install path in that host's shell.
      command[#command + 1] = "sh"
      command[#command + 1] = "-c"
      command[#command + 1] = 'python=$1; shift; exec "$python" "${FREX_HOME:-$HOME/.local/share/frex}/frex/tree.py" "$@"'
      command[#command + 1] = "frex"
      command[#command + 1] = python
    else
      command[#command + 1] = python
      command[#command + 1] = script
    end
    -- The tree sizes itself: the width you last gave a tree, else this one.
    command[#command + 1] = "--width"
    command[#command + 1] = tostring(opts.width or opts.ratio or 0.25)
    for _, a in ipairs(extra or {}) do command[#command + 1] = a end
    if anchor then
      command[#command + 1] = "--follow"
      command[#command + 1] = anchor
    end
    command[#command + 1] = cwd
    local right = saved_side() == "right"
    local width = opts.width or opts.ratio or 0.25
    local res, err = rex.session.new_split{
      anchor_id = layout_root(win, focused.block_id),
      direction = "horizontal",
      side = right and "after" or "before",
      ratio = right and 1 - width or width,
      focus = true,
      layout = {
        block = {
          flavor = TERMINAL .. ".shell",
          label = LABEL,
          options = { command = command, cwd = cwd },
        },
      },
    }
    if err then error(err, 0) end
    return res
  end

  local function focused_block(ctx)
    local focused = ctx.block_id and block_info(ctx.block_id)
    if not focused then error("no focused block", 0) end
    return focused
  end

  rex.action{
    name = "frex_tree",
    title = "Toggle File Tree",
    description = "Show the project tree with git status colours beside this terminal",
    keywords = "files project explorer git tree",
    run = function(ctx)
      local focused = focused_block(ctx)
      -- Like IntelliJ's Cmd+1: focus the tree if it's open elsewhere,
      -- close it if it's focused, open it if there's none.
      local existing = tree_in(focused.window_id)
      if existing and existing ~= focused.block_id then
        rex.session.focus_block{ block_id = existing }
        return { focused = existing }
      elseif existing then
        rex.call("block.close", { session_id = ctx.session_id, block_id = existing })
        return { closed = existing }
      end
      return open_tree(focused)
    end,
  }

  rex.action{
    name = "frex_find",
    title = "Go to File",
    description = "Find a file in the project by a fuzzy path and open it",
    keywords = "files find fuzzy open goto jump path search",
    run = function(ctx)
      local focused = focused_block(ctx)
      local tree = tree_in(focused.window_id)
      if not tree then return open_tree(focused, { "--find" }) end
      -- The tree opens its finder on Ctrl+P.
      rex.session.focus_block{ block_id = tree }
      rex.call("block.event", {
        session_id = ctx.session_id,
        block_id = tree,
        event = { type = "key", payload = {
          key = "key_p", mods = "ctrl", consumed_mods = "", text = "",
          unshifted_codepoint = 112, composing = false, action = "press",
        } },
      })
      return { find = tree }
    end,
  }

  local step = opts.step or 0.05
  rex.action{
    name = "frex_tree_wider",
    title = "File Tree: Wider",
    keywords = "files tree resize width grow",
    repeats = true,
    run = function(ctx) return resize_tree(ctx, step, opts) end,
  }
  rex.action{
    name = "frex_tree_narrower",
    title = "File Tree: Narrower",
    keywords = "files tree resize width shrink",
    repeats = true,
    run = function(ctx) return resize_tree(ctx, -step, opts) end,
  }

  -- The viewer edits files. Pass it Cmd+S, Cmd+Z and Shift+Cmd+Z, as keys it
  -- reads in the kitty keyboard protocol. In any other pane the key goes on
  -- to the pane as if it weren't bound.
  if opts.editor_keys ~= false then
    local keys = {
      ["cmd+s"] = { "key_s", 115, "super" },
      ["cmd+z"] = { "key_z", 122, "super" },
      ["shift+cmd+z"] = { "key_z", 122, "shift+super" },
    }
    for combo, k in pairs(keys) do
      rex.bind(combo, function(ctx)
        local b = ctx.block_id and block_info(ctx.block_id)
        if not (b and b.label == VIEWER) then return false end
        rex.call("block.event", {
          session_id = ctx.session_id,
          block_id = ctx.block_id,
          event = { type = "key", payload = {
            key = k[1], mods = k[3], consumed_mods = "", text = "",
            unshifted_codepoint = k[2], composing = false, action = "press",
          } },
        })
        return true
      end)
    end
  end

  if opts.key ~= false then
    rex.bind(opts.key or "cmd+shift+e", "frex_tree")
  end
  if opts.find_key ~= false then
    rex.bind(opts.find_key or "cmd+shift+o", "frex_find")
  end
  if opts.wider_key ~= false then
    rex.bind(opts.wider_key or "ctrl+cmd+right", "frex_tree_wider")
  end
  if opts.narrower_key ~= false then
    rex.bind(opts.narrower_key or "ctrl+cmd+left", "frex_tree_narrower")
  end
end

return M

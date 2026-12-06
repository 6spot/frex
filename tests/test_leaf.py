"""Headless tests for Leaf integration in frex.

Run from the checkout:  python3 -m unittest discover -s tests
"""
import importlib.util
import os
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name, filename):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, "..", "frex", filename))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


leaf = _load("leaf_mod", "leaf.py")
keys = _load("keys_mod", "keys.py")
icons = _load("icons_mod", "icons.py")
rex_icons = _load("rex_icons_mod", "rex_icons.py")


class LeafRoutingTests(unittest.TestCase):
    def test_should_open_rich_formats(self):
        for path in ("paper.pdf", "book.epub", "deck.pptx", "data.xlsx", "table.csv",
                     "arch.excalidraw", "scene.glb", "track.mp3", "DOC.PDF"):
            self.assertTrue(leaf.should_open(path, bin_path="/usr/bin/leaf"), path)

    def test_should_not_auto_open_code_or_markdown(self):
        for path in ("main.py", "README.md", "index.html", "photo.png", "App.java"):
            self.assertFalse(leaf.should_open(path, bin_path="/usr/bin/leaf"), path)

    def test_should_open_respects_missing_binary_and_env_toggle(self):
        with mock.patch.object(leaf, "find_bin", return_value=None):
            self.assertFalse(leaf.should_open("paper.pdf"))
        with mock.patch.dict(os.environ, {"FREX_LEAF_AUTO": "0"}):
            self.assertFalse(leaf.should_open("paper.pdf", bin_path="/usr/bin/leaf"))

    def test_open_argv_variants(self):
        self.assertEqual(
            leaf.open_argv("/repo/arch.excalidraw", bin_path="/opt/leaf"),
            (["/opt/leaf", "board", "/repo/arch.excalidraw"], "arch.excalidraw"),
        )
        self.assertEqual(
            leaf.open_argv("/repo/phone.glb", bin_path="/opt/leaf"),
            (["/opt/leaf", "open", "--model", "/repo/phone.glb"], "phone.glb"),
        )
        self.assertEqual(
            leaf.open_argv("/repo/spec.pdf", bin_path="/opt/leaf"),
            (["/opt/leaf", "open", "/repo/spec.pdf"], "spec.pdf"),
        )

    def test_review_argv_modes(self):
        row = SimpleNamespace(rel="src/app.py", is_dir=False)
        self.assertEqual(
            leaf.review_argv(row=row, branch_mode=True, base="origin/main", reply_to="blk-agent", bin_path="/opt/leaf"),
            (["/opt/leaf", "review", "--reply-to", "blk-agent", "--base", "origin/main"], "review:branch"),
        )
        self.assertEqual(
            leaf.review_argv(row=row, branch_mode=True, base=None, reply_to="blk-agent", bin_path="/opt/leaf"),
            (["/opt/leaf", "review", "--reply-to", "blk-agent", "--branch"], "review:branch"),
        )
        self.assertEqual(
            leaf.review_argv(row=row, branch_mode=False, changed=True, reply_to="blk-agent", bin_path="/opt/leaf"),
            (["/opt/leaf", "review", "--reply-to", "blk-agent", "src/app.py"], "review:app.py"),
        )
        self.assertEqual(
            leaf.review_argv(row=row, branch_mode=False, changed=False, reply_to="blk-agent", bin_path="/opt/leaf"),
            (["/opt/leaf", "review", "--reply-to", "blk-agent"], "review"),
        )

    def test_plan_argv(self):
        self.assertEqual(
            leaf.plan_argv("/repo/PLAN.md", reply_to="blk-agent", bin_path="/opt/leaf"),
            (["/opt/leaf", "plan", "--reply-to", "blk-agent", "/repo/PLAN.md"], "plan:PLAN.md"),
        )


class LeafPlacementTests(unittest.TestCase):
    def test_prefers_viewer_right_then_anchor_above_then_tree_right(self):
        blocks = [
            {"block_id": "tree", "window_id": "w1", "label": "Files", "placement": "placed"},
            {"block_id": "agent", "window_id": "w1", "label": "zsh", "placement": "placed"},
            {"block_id": "viewer", "window_id": "w1", "label": "Viewer", "placement": "placed"},
            {"block_id": "other", "window_id": "w2", "label": "Viewer", "placement": "placed"},
        ]
        self.assertEqual(
            leaf.pick_placement(blocks, me="tree", anchor="agent"),
            [
                ["-b", "viewer", "--split", "right", "--ratio", "55"],
                ["-b", "agent", "--split", "above", "--ratio", "65"],
                ["-b", "tree", "--split", "right", "--ratio", "70"],
            ],
        )

    def test_without_viewer_places_above_anchor(self):
        blocks = [
            {"block_id": "tree", "window_id": "w1", "label": "Files", "placement": "placed"},
            {"block_id": "agent", "window_id": "w1", "label": "claude", "placement": "placed"},
        ]
        self.assertEqual(
            leaf.pick_placement(blocks, me="tree", anchor="agent"),
            [
                ["-b", "agent", "--split", "above", "--ratio", "65"],
                ["-b", "tree", "--split", "right", "--ratio", "70"],
            ],
        )

    def test_from_viewer_splits_right_of_viewer_without_duplicate(self):
        blocks = [
            {"block_id": "tree", "window_id": "w1", "label": "Files", "placement": "placed"},
            {"block_id": "viewer", "window_id": "w1", "label": "Viewer", "placement": "placed"},
        ]
        self.assertEqual(
            leaf.pick_placement(blocks, me="viewer", viewer="viewer"),
            [["-b", "viewer", "--split", "right", "--ratio", "55"]],
        )


class LeafHandlersAndKeysTests(unittest.TestCase):
    def test_keys_registered_and_overridable(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = os.path.join(tmp, "keys.conf")
            with open(cfg, "w") as f:
                f.write("[tree]\nleaf_open = ctrl+l\n")
            km = keys.KeyMap("tree", path=cfg)
            self.assertEqual(km.errors, [])
            self.assertEqual(km.get("ctrl+l"), "leaf_open")
            self.assertIsNone(km.get("L"))
            self.assertEqual(km.get("R"), "leaf_review")
            self.assertEqual(km.get("P"), "leaf_plan")

            vkm = keys.KeyMap("viewer", path=cfg)
            self.assertEqual(vkm.errors, [])
            self.assertEqual(vkm.get("L"), "leaf_open")

    def test_handle_tree_plan_rejects_non_markdown(self):
        msgs = []
        app = SimpleNamespace(say=msgs.append)
        row = SimpleNamespace(path="/repo/main.py", rel="main.py", is_dir=False, deleted=False)
        self.assertTrue(leaf.handle_tree(app, "leaf_plan", row))
        self.assertIn("Markdown", msgs[-1])

    def test_handle_tree_review_reports_clean_repo(self):
        msgs = []
        status = SimpleNamespace(is_repo=True, files={}, dirs={}, base="main")
        app = SimpleNamespace(
            say=msgs.append,
            tree=SimpleNamespace(root="/repo", branch_mode=False, status=status),
            viewer=SimpleNamespace(anchor="agent", me="tree"),
        )
        with mock.patch.object(leaf, "find_bin", return_value="/opt/leaf"):
            self.assertTrue(leaf.handle_tree(app, "leaf_review", None))
        self.assertEqual(msgs[-1], "no changes to review")

    def test_handle_tree_review_invokes_launch_with_reply_to(self):
        msgs = []
        status = SimpleNamespace(
            is_repo=True,
            files={"src/a.py": (1, " M")},
            dirs={},
            base="main",
            of=lambda rel, is_dir: (1, " M") if rel == "src/a.py" else (None, None),
        )
        app = SimpleNamespace(
            say=msgs.append,
            tree=SimpleNamespace(root="/repo", branch_mode=False, status=status),
            viewer=SimpleNamespace(anchor="blk-agent", me="blk-tree"),
        )
        row = SimpleNamespace(path="/repo/src/a.py", rel="src/a.py", is_dir=False, deleted=False)
        with mock.patch.object(leaf, "find_bin", return_value="/opt/leaf"), \
             mock.patch.object(leaf, "launch", return_value=None) as launch_mock:
            self.assertTrue(leaf.handle_tree(app, "leaf_review", row))
        launch_mock.assert_called_once_with(
            ["/opt/leaf", "review", "--reply-to", "blk-agent", "src/a.py"],
            "review:a.py",
            cwd="/repo",
            anchor="blk-agent",
            me="blk-tree",
        )

    def test_handle_viewer_opens_doc_in_leaf(self):
        msgs = []
        viewer_app = SimpleNamespace(say=msgs.append)
        doc = SimpleNamespace(path="/repo/README.md", name="README.md", cwd="/repo")
        with mock.patch.dict(os.environ, {"REX_BLOCK": "blk-viewer"}), \
             mock.patch.object(leaf, "find_bin", return_value="/opt/leaf"), \
             mock.patch.object(leaf, "launch", return_value=None) as launch_mock:
            self.assertTrue(leaf.handle_viewer(viewer_app, "leaf_open", doc))
        launch_mock.assert_called_once_with(
            ["/opt/leaf", "open", "/repo/README.md"],
            "README.md",
            cwd="/repo",
            viewer="blk-viewer",
        )
        self.assertEqual(msgs[-1], "Opening README.md in Leaf")


class RexIconsTests(unittest.TestCase):
    def test_rex_style_icons_applied(self):
        self.assertEqual(icons.icon_for("notes.md")[0], "\uf48a")
        self.assertEqual(icons.icon_for("private-key.pem")[0], "\U000F1184")
        self.assertEqual(icons.icon_for("app.jar")[0], "\U000F03D7")
        self.assertEqual(icons.icon_for("arch.excalidraw")[0], "\U000F0F49")
        self.assertEqual(icons.icon_for("sheet.xlsx")[0], "\U000F021B")
        self.assertEqual(icons.icon_for("src", is_dir=True)[0], "\ue5ff")
        self.assertEqual(icons.icon_for("src", is_dir=True, is_open=True)[0], "\ue5fe")

    def test_classic_style_opt_out(self):
        with mock.patch.dict(os.environ, {"FREX_ICON_STYLE": "classic"}):
            classic = _load("icons_classic", "icons.py")
        self.assertEqual(classic.icon_for("notes.md")[0], "\ue609")

    def test_all_rex_glyphs_are_valid_single_cells_and_in_rex_font(self):
        all_icons = [rex_icons.FOLDER, rex_icons.FOLDER_OPEN, rex_icons.DEFAULT]
        all_icons += list(rex_icons.EXT.values()) + list(rex_icons.NAME.values())
        for glyph, rgb in all_icons:
            self.assertEqual(len(glyph), 1)
            self.assertEqual(len(rgb), 3)
        ttf = "/Applications/Rex.app/Contents/Resources/swift-ghostty_GhosttyRender.bundle/Contents/Resources/SymbolsNerdFont-Regular.ttf"
        if os.path.exists(ttf):
            import struct
            with open(ttf, "rb") as f:
                data = f.read()
            nt = struct.unpack(">H", data[4:6])[0]
            cmap_off = next(
                struct.unpack(">I", data[20 + i * 16:24 + i * 16])[0]
                for i in range(nt) if data[12 + i * 16:16 + i * 16] == b"cmap"
            )
            n_sub = struct.unpack(">H", data[cmap_off + 2:cmap_off + 4])[0]
            cps = set()
            for i in range(n_sub):
                t = cmap_off + struct.unpack(">I", data[cmap_off + 8 + i * 8:cmap_off + 12 + i * 8])[0]
                fmt = struct.unpack(">H", data[t:t + 2])[0]
                if fmt == 4:
                    sc = struct.unpack(">H", data[t + 6:t + 8])[0] // 2
                    ends = struct.unpack(f">{sc}H", data[t + 14:t + 14 + 2 * sc])
                    starts = struct.unpack(f">{sc}H", data[t + 16 + 2 * sc:t + 16 + 4 * sc])
                    for s, e in zip(starts, ends):
                        if s != 0xFFFF:
                            cps.update(range(s, e + 1))
                elif fmt == 12:
                    ng = struct.unpack(">I", data[t + 12:t + 16])[0]
                    for g in range(ng):
                        s, e, _ = struct.unpack(">III", data[t + 16 + g * 12:t + 28 + g * 12])
                        cps.update(range(s, e + 1))
            for glyph, _ in all_icons:
                self.assertIn(ord(glyph), cps, f"U+{ord(glyph):04X} missing from Rex font")


if __name__ == "__main__":
    unittest.main()

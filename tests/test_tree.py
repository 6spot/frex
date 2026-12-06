"""Headless tests for the tree's Go to File: the index and the fuzzy matcher.

Run from the checkout:  python3 -m unittest discover -s tests
"""
import importlib.util
import os
import shutil
import subprocess
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("tree", os.path.join(HERE, "..", "frex", "tree.py"))
t = importlib.util.module_from_spec(spec)
spec.loader.exec_module(t)

FILES = [
    "kernel/src/main/java/org/school/kernel/domain/Day.java",
    "kernel/src/main/java/org/school/kernel/domain/Lesson.java",
    "kernel/src/main/java/org/school/kernel/planning/LessonEntity.java",
    "kernel/src/main/java/org/school/kernel/domain/Assignment.java",
    "notes/school-day-policies.md",
    "spec/01-kernel/rules.md",
    "spec/02-verification/rules.md",
    "pom.xml",
    "kernel/pom.xml",
]


def best(query, files=FILES):
    q, _ = t.parse_query(query)
    scored = [(m[0], p) for p in files for m in [t.fuzzy(q, p)] if m]
    return [p for _, p in sorted(scored, reverse=True)]


class Fuzzy(unittest.TestCase):
    def test_file_name_wins(self):
        self.assertEqual(best("day")[0], FILES[0])
        self.assertEqual(best("Lesson")[:2], [FILES[1], FILES[2]])
        self.assertEqual(best("pom")[0], "pom.xml")

    def test_scattered_letters_and_paths(self):
        self.assertEqual(best("kdomday"), [FILES[0]])
        self.assertEqual(best("02/rules")[0], "spec/02-verification/rules.md")
        self.assertEqual(best("AssJava")[0], FILES[3])

    def test_no_match(self):
        self.assertIsNone(t.fuzzy("zzz", "pom.xml"))

    def test_positions_mark_the_name(self):
        _, pos = t.fuzzy("day", FILES[0])
        self.assertEqual([FILES[0][p] for p in pos], ["D", "a", "y"])

    def test_line_suffix(self):
        self.assertEqual(t.parse_query("Day.java:42"), ("day.java", 42))
        self.assertEqual(t.parse_query(" Day "), ("day", None))


class Icons(unittest.TestCase):
    def test_types_and_names(self):
        icons = t.icons
        self.assertEqual(icons.icon_for("main.py"), icons.EXT[".py"])
        self.assertEqual(icons.icon_for("Dockerfile.dev"), icons.NAME["Dockerfile"])
        self.assertEqual(icons.icon_for("BUILD"), icons.EXT[".bazel"])
        self.assertEqual(icons.icon_for("whatever"), icons.DEFAULT)
        self.assertEqual(icons.icon_for("src", is_dir=True, is_open=True), icons.FOLDER_OPEN)

    def test_every_icon_is_one_cell(self):
        for glyph, rgb in list(t.icons.EXT.values()) + list(t.icons.NAME.values()):
            self.assertEqual(len(glyph), 1)
            self.assertEqual(len(rgb), 3)

    def test_256_colours(self):
        self.assertEqual(t.icons.xterm256((0, 0, 0)), 16)
        self.assertEqual(t.icons.xterm256((255, 255, 255)), 231)


class Settings(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="frex-test-")
        self.old = os.environ.get("XDG_STATE_HOME")
        os.environ["XDG_STATE_HOME"] = self.dir

    def tearDown(self):
        if self.old is None:
            os.environ.pop("XDG_STATE_HOME", None)
        else:
            os.environ["XDG_STATE_HOME"] = self.old
        shutil.rmtree(self.dir, ignore_errors=True)

    def test_round_trip(self):
        self.assertEqual(t.load_settings(), {})
        t.save_settings(show_ignored=False)
        t.save_settings(other=1)
        self.assertEqual(t.load_settings(), {"show_ignored": False, "other": 1})
        self.assertTrue(t.settings_path().startswith(self.dir))

    def test_broken_file_is_ignored(self):
        os.makedirs(os.path.dirname(t.settings_path()))
        with open(t.settings_path(), "w") as f:
            f.write("{not json")
        self.assertEqual(t.load_settings(), {})


class Index(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="frex-test-")
        for rel in ("a/one.txt", "a/b/two.txt", "node_modules/x/skip.js", ".git/config", "ignored.log"):
            os.makedirs(os.path.dirname(os.path.join(self.dir, rel)) or self.dir, exist_ok=True)
            open(os.path.join(self.dir, rel), "w").close()

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def test_walk_outside_git(self):
        files = t.list_files(self.dir)
        self.assertIn("a/b/two.txt", files)
        self.assertNotIn("node_modules/x/skip.js", files)
        self.assertNotIn(".git/config", files)

    @unittest.skipIf(shutil.which("git") is None, "needs git")
    def test_git_view(self):
        shutil.rmtree(os.path.join(self.dir, ".git"))
        subprocess.run(["git", "init", "-q"], cwd=self.dir, check=True)
        with open(os.path.join(self.dir, ".gitignore"), "w") as f:
            f.write("*.log\nnode_modules/\n")
        files = t.list_files(self.dir)
        self.assertEqual(files, [".gitignore", "a/b/two.txt", "a/one.txt"])


if __name__ == "__main__":
    unittest.main()

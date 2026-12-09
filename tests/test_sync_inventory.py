import io
import contextlib
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from sync_inventory import main, public_projects, render_projects_toml  # noqa: E402

INVENTORY = '''
[[project]]
slug = "alpha"
name = "Alpha"
one_liner = "Public one with a \\"quote\\"."
status = "running"
started = "2026-07"
stack = ["Python", "SQLite"]
repo = "https://github.com/noahfoster2174/alpha"
writeup = false
featured = true
public = true
notes = "private remark that must not leak"

[[project]]
slug = "secret"
name = "Secret"
public = false
notes = "never on the site"

[[project]]
slug = "unset"
name = "Unset"
'''


class SyncTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.inv = self.root / "inventory.toml"
        self.inv.write_text(INVENTORY, encoding="utf-8")
        self.target = self.root / "projects.toml"

    def tearDown(self):
        self.tmp.cleanup()

    def run_main(self, *args):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return main(["--inventory", str(self.inv), "--target", str(self.target), *args])

    def test_only_public_true_projects_are_written(self):
        self.assertEqual(self.run_main(), 0)
        data = tomllib.loads(self.target.read_text(encoding="utf-8"))
        self.assertEqual([p["slug"] for p in data["project"]], ["alpha"])

    def test_private_keys_and_names_never_appear(self):
        self.run_main()
        text = self.target.read_text(encoding="utf-8")
        for word in ("public", "notes", "secret", "Secret", "never on the site", "Unset"):
            self.assertNotIn(word, text)

    def test_round_trips_values_including_quotes(self):
        self.run_main()
        data = tomllib.loads(self.target.read_text(encoding="utf-8"))["project"][0]
        self.assertEqual(data["one_liner"], 'Public one with a "quote".')
        self.assertEqual(data["stack"], ["Python", "SQLite"])
        self.assertIs(data["featured"], True)

    def test_check_mode(self):
        self.assertEqual(self.run_main("--check"), 1)
        self.run_main()
        self.assertEqual(self.run_main("--check"), 0)

    def test_deterministic(self):
        inv = tomllib.loads(INVENTORY)
        self.assertEqual(render_projects_toml(public_projects(inv)), render_projects_toml(public_projects(inv)))

    def test_table_without_slug_is_an_error(self):
        self.inv.write_text('[[project]]\nname = "x"\npublic = true\n', encoding="utf-8")
        self.assertEqual(self.run_main(), 2)


if __name__ == "__main__":
    unittest.main()

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from build_projects import ProjectsError, load_projects  # noqa: E402

FIXTURES = Path(__file__).resolve().parent / "fixtures"

DUP_SLUG_TOML = """
[[project]]
slug = "alpha"
name = "Alpha"
one_liner = "One."
status = "running"
started = "2026-07"
stack = ["Python"]

[[project]]
slug = "alpha"
name = "Alpha again"
one_liner = "Two."
status = "paused"
started = "2026-03"
stack = ["Docker"]
"""

BAD_STATUS_TOML = """
[[project]]
slug = "beta"
name = "Beta"
one_liner = "Two."
status = "sleeping"
started = "2026-03"
stack = ["Docker"]
"""

WRITEUP_TRUE_NO_FILE_TOML = """
[[project]]
slug = "beta"
name = "Beta"
one_liner = "Two."
status = "paused"
started = "2026-03"
stack = ["Docker"]
writeup = true
"""

NO_ONE_LINER_TOML = """
[[project]]
slug = "beta"
name = "Beta"
status = "paused"
started = "2026-03"
stack = ["Docker"]
"""


def write_tmp(text):
    path = Path(tempfile.mkdtemp()) / "projects.toml"
    path.write_text(text, encoding="utf-8")
    return path


class LoadProjectsTests(unittest.TestCase):
    def test_loads_two_projects_in_file_order(self):
        projects = load_projects(FIXTURES / "projects.toml", FIXTURES / "writeups")
        self.assertEqual([p.slug for p in projects], ["alpha", "beta"])
        self.assertEqual(projects[0].stack, ("Python", "SQLite"))
        self.assertFalse(projects[1].featured)
        self.assertIsNone(projects[1].repo)

    def test_duplicate_slug_fails_naming_it(self):
        with self.assertRaisesRegex(ProjectsError, "alpha"):
            load_projects(write_tmp(DUP_SLUG_TOML), FIXTURES / "writeups")

    def test_unknown_status_fails_naming_slug(self):
        with self.assertRaisesRegex(ProjectsError, "beta.*status"):
            load_projects(write_tmp(BAD_STATUS_TOML), FIXTURES / "writeups")

    def test_missing_writeup_file_fails_naming_path(self):
        with self.assertRaisesRegex(ProjectsError, "writeups/beta.md"):
            load_projects(write_tmp(WRITEUP_TRUE_NO_FILE_TOML), FIXTURES / "writeups")

    def test_missing_required_field_fails(self):
        with self.assertRaisesRegex(ProjectsError, "one_liner"):
            load_projects(write_tmp(NO_ONE_LINER_TOML), FIXTURES / "writeups")


if __name__ == "__main__":
    unittest.main()

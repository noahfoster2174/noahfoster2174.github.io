import contextlib
import io
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from build_projects import (  # noqa: E402
    GENERATED_COMMENT,
    Project,
    ProjectsError,
    build,
    load_projects,
    main,
    markdown_to_html,
    render_catalogue,
    render_readme_section,
    render_writeup,
    update_readme,
)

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


class RenderCatalogueTests(unittest.TestCase):
    def setUp(self):
        self.html = render_catalogue(load_projects(FIXTURES / "projects.toml", FIXTURES / "writeups"))

    def test_generated_comment_is_line_two(self):
        self.assertEqual(self.html.splitlines()[1], GENERATED_COMMENT)

    def test_lists_projects_in_order_with_zero_padded_numbers(self):
        self.assertLess(self.html.index("alpha"), self.html.index("beta"))
        self.assertIn('<span class="catalogue-num" aria-hidden="true">01</span>', self.html)
        self.assertIn('<span class="catalogue-num" aria-hidden="true">02</span>', self.html)

    def test_status_badges_use_four_classes_and_labels(self):
        self.assertIn('class="status-badge status-badge--running">Running<', self.html)
        self.assertIn('class="status-badge status-badge--paused">Paused<', self.html)

    def test_writeup_link_only_when_writeup_true(self):
        self.assertIn('href="projects/alpha.html"', self.html)
        self.assertNotIn('href="projects/beta.html"', self.html)

    def test_repo_link_only_when_repo_set(self):
        self.assertIn('href="https://github.com/noahfoster2174/alpha"', self.html)
        self.assertEqual(self.html.count('class="catalogue-github"'), 1)

    def test_deterministic(self):
        again = render_catalogue(load_projects(FIXTURES / "projects.toml", FIXTURES / "writeups"))
        self.assertEqual(self.html, again)

    def test_escapes_text_fields(self):
        p = Project(slug="x", name="A & B <c>", one_liner="q", status="done", started="2026-01",
                    stack=(), repo=None, writeup=False, thumb=None, featured=False)
        self.assertIn("A &amp; B &lt;c&gt;", render_catalogue([p]))


class RenderWriteupTests(unittest.TestCase):
    def setUp(self):
        self.alpha = load_projects(FIXTURES / "projects.toml", FIXTURES / "writeups")[0]
        body = markdown_to_html((FIXTURES / "writeups/alpha.md").read_text())
        self.html = render_writeup(self.alpha, body)

    def test_generated_comment_is_line_two(self):
        self.assertEqual(self.html.splitlines()[1], GENERATED_COMMENT)

    def test_links_are_relative_to_parent(self):
        self.assertIn('href="../projects.html"', self.html)
        self.assertIn('href="../index.html"', self.html)
        self.assertIn('content="https://noahfoster2174.github.io/projects/alpha.html"', self.html)

    def test_facts_strip_has_status_started_stack_and_repo(self):
        for s in ["Running", "2026-07", "Python", "SQLite", "https://github.com/noahfoster2174/alpha"]:
            self.assertIn(s, self.html)

    def test_markdown_body_rendered(self):
        self.assertIn("<h1>Not a header</h1>", self.html)
        self.assertIn("2 &lt; 3", self.html)
        self.assertIn("&amp; ampersand", self.html)

    def test_badge_and_repo_link_styles_are_present(self):
        self.assertIn(".status-badge--running", self.html)
        self.assertIn(".catalogue-github {", self.html.split("</style>")[0])

    def test_no_repo_omits_repo_link(self):
        beta = load_projects(FIXTURES / "projects.toml", FIXTURES / "writeups")[1]
        self.assertNotIn('class="catalogue-github"', render_writeup(beta, "<p>x</p>"))


class ReadmeTests(unittest.TestCase):

    def test_only_featured_projects_listed(self):
        section = render_readme_section(load_projects(FIXTURES / "projects.toml", FIXTURES / "writeups"))
        self.assertIn("**[Alpha](", section)
        self.assertNotIn("Beta", section)

    def test_no_repo_links_to_writeup_page(self):
        p = Project(slug="gamma", name="Gamma", one_liner="g", status="done", started="2026-01",
                    stack=(), repo=None, writeup=True, thumb=None, featured=True)
        self.assertIn("(https://noahfoster2174.github.io/projects/gamma.html)", render_readme_section([p]))

    def test_update_replaces_between_markers_and_reports_change(self):
        path = write_tmp("# Me\n\n<!-- projects:start -->\nold\n<!-- projects:end -->\n\n## Links\n")
        projects = load_projects(FIXTURES / "projects.toml", FIXTURES / "writeups")
        self.assertTrue(update_readme(path, projects))
        text = path.read_text()
        self.assertNotIn("old", text)
        self.assertIn("## Links", text)
        self.assertFalse(update_readme(path, projects))

    def test_missing_markers_fail_naming_path(self):
        path = write_tmp("# Me\n")
        with self.assertRaisesRegex(ProjectsError, str(path)):
            update_readme(path, [])


class BuildTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        shutil.copy(FIXTURES / "projects.toml", self.root / "projects.toml")
        shutil.copytree(FIXTURES / "writeups", self.root / "writeups")

    def test_writes_catalogue_and_writeup_pages(self):
        build(self.root, readme=None)
        self.assertTrue((self.root / "projects.html").exists())
        self.assertTrue((self.root / "projects/alpha.html").exists())
        self.assertFalse((self.root / "projects/beta.html").exists())

    def test_removes_stale_pages(self):
        (self.root / "projects").mkdir()
        (self.root / "projects/old.html").write_text("stale")
        build(self.root, readme=None)
        self.assertFalse((self.root / "projects/old.html").exists())

    def test_two_runs_are_byte_identical(self):
        build(self.root, readme=None)
        first = (self.root / "projects.html").read_bytes(), (self.root / "projects/alpha.html").read_bytes()
        build(self.root, readme=None)
        self.assertEqual(first, ((self.root / "projects.html").read_bytes(), (self.root / "projects/alpha.html").read_bytes()))

    def test_check_mode_exits_1_when_outputs_differ_and_0_when_current(self):
        self.assertEqual(main(["--root", str(self.root), "--check"]), 1)
        self.assertEqual(main(["--root", str(self.root)]), 0)
        self.assertEqual(main(["--root", str(self.root), "--check"]), 0)

    def test_validation_error_exits_2_with_message(self):
        (self.root / "projects.toml").write_text(BAD_STATUS_TOML)
        with contextlib.redirect_stderr(io.StringIO()) as err:
            self.assertEqual(main(["--root", str(self.root)]), 2)
        self.assertIn("status", err.getvalue())


if __name__ == "__main__":
    unittest.main()

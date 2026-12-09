import contextlib
import io
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from build_projects import (
    STATUS_LABELS,  # noqa: E402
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


_TMP = tempfile.TemporaryDirectory()
unittest.addModuleCleanup(_TMP.cleanup)


def write_tmp(text, name="projects.toml"):
    path = Path(tempfile.mkdtemp(dir=_TMP.name)) / name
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


    def test_slug_must_be_lowercase_url_safe(self):
        toml = NO_ONE_LINER_TOML.replace('slug = "beta"', 'slug = "Bad Slug"').replace(
            'status =', 'one_liner = "x"\nstatus =')
        with self.assertRaisesRegex(ProjectsError, "Bad Slug"):
            load_projects(write_tmp(toml), FIXTURES / "writeups")

    def test_started_rejects_trailing_newline(self):
        toml = BAD_STATUS_TOML.replace("sleeping", "paused").replace(
            '"2026-03"', '"2026-03\\n"')
        with self.assertRaisesRegex(ProjectsError, "started"):
            load_projects(write_tmp(toml), FIXTURES / "writeups")

    def test_no_project_tables_fails(self):
        toml = BAD_STATUS_TOML.replace("[[project]]", "[[projects]]")
        with self.assertRaisesRegex(ProjectsError, r"no \[\[project\]\]"):
            load_projects(write_tmp(toml), FIXTURES / "writeups")


class RenderCatalogueTests(unittest.TestCase):
    def setUp(self):
        self.html = render_catalogue(load_projects(FIXTURES / "projects.toml", FIXTURES / "writeups"))

    def test_generated_comment_is_line_two(self):
        self.assertEqual(self.html.splitlines()[1], GENERATED_COMMENT)

    def test_lists_projects_in_order_with_zero_padded_numbers(self):
        self.assertLess(self.html.index("alpha"), self.html.index("beta"))
        self.assertIn('<span class="catalogue-num" aria-hidden="true">01</span>', self.html)
        self.assertIn('<span class="catalogue-num" aria-hidden="true">02</span>', self.html)

    def test_retired_status_has_label_and_badge_style(self):
        self.assertEqual(STATUS_LABELS["retired"], "Retired")
        self.assertIn(".status-badge--retired", self.html)

    def test_status_badges_use_four_classes_and_labels(self):
        self.assertIn('class="status-badge status-badge--running">Running<', self.html)
        self.assertIn('class="status-badge status-badge--paused">Paused<', self.html)

    def test_writeup_link_only_when_writeup_true(self):
        self.assertIn('href="projects/alpha.html"', self.html)
        self.assertNotIn('href="projects/beta.html"', self.html)

    def test_stack_pills_listed_on_each_card(self):
        self.assertIn('<li class="pill">SQLite</li>', self.html)
        self.assertIn('<li class="pill">Docker</li>', self.html)

    def test_repo_link_only_when_repo_set(self):
        self.assertIn('href="https://github.com/noahfoster2174/alpha"', self.html)
        self.assertEqual(self.html.count('class="catalogue-github"'), 1)

    def test_thumb_alt_used_when_set_else_name(self):
        self.assertIn('alt="Alpha homepage"', self.html)
        p = Project(slug="x", name="Xname", one_liner="q", status="done", started="2026-01",
                    stack=(), repo=None, writeup=False, thumb="a.png", thumb_alt=None, featured=False)
        self.assertIn('alt="Xname"', render_catalogue([p]))

    def test_unknown_status_raises_projects_error(self):
        p = Project(slug="x", name="X", one_liner="q", status="bogus", started="2026-01",
                    stack=(), repo=None, writeup=False, thumb=None, thumb_alt=None, featured=False)
        with self.assertRaisesRegex(ProjectsError, "bogus"):
            render_catalogue([p])
        with self.assertRaisesRegex(ProjectsError, "bogus"):
            render_writeup(p, "<p>x</p>")

    def test_deterministic(self):
        again = render_catalogue(load_projects(FIXTURES / "projects.toml", FIXTURES / "writeups"))
        self.assertEqual(self.html, again)

    def test_escapes_text_fields(self):
        p = Project(slug="x", name="A & B <c>", one_liner="q", status="done", started="2026-01",
                    stack=(), repo=None, writeup=False, thumb=None, thumb_alt=None, featured=False)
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

    def test_facts_strip_is_escaped(self):
        p = Project(slug="x", name="A & B <c>", one_liner="q", status="done", started="2026-01",
                    stack=("C<>&",), repo="https://example.com/?a=1&b=2", writeup=True,
                    thumb=None, thumb_alt=None, featured=False)
        html = render_writeup(p, "<p>x</p>")
        self.assertIn("A &amp; B &lt;c&gt;", html)
        self.assertIn("C&lt;&gt;&amp;", html)
        self.assertIn("a=1&amp;b=2", html)
        self.assertNotIn("C<>&", html)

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
                    stack=(), repo=None, writeup=True, thumb=None, thumb_alt=None, featured=True)
        self.assertIn("(https://noahfoster2174.github.io/projects.html)", render_readme_section([p]))

    def test_update_replaces_between_markers_and_reports_change(self):
        path = write_tmp("# Me\n\n<!-- projects:start -->\nold\n<!-- projects:end -->\n\n## Links\n")
        projects = load_projects(FIXTURES / "projects.toml", FIXTURES / "writeups")
        self.assertTrue(update_readme(path, projects))
        text = path.read_text()
        self.assertNotIn("old", text)
        self.assertIn("## Links", text)
        self.assertFalse(update_readme(path, projects))

    def test_crlf_readme_keeps_untouched_lines(self):
        path = write_tmp("# Me\r\n\r\n<!-- projects:start -->\r\nold\r\n<!-- projects:end -->\r\n\r\n## Links\r\n", "README.md")
        projects = load_projects(FIXTURES / "projects.toml", FIXTURES / "writeups")
        self.assertTrue(update_readme(path, projects))
        raw = path.read_bytes()
        self.assertTrue(raw.startswith(b"# Me\r\n\r\n<!-- projects:start -->"))
        self.assertTrue(raw.endswith(b"<!-- projects:end -->\r\n\r\n## Links\r\n"))

    def test_missing_markers_fail_naming_path(self):
        path = write_tmp("# Me\n")
        with self.assertRaisesRegex(ProjectsError, str(path)):
            update_readme(path, [])


def quiet_main(argv):
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return main(argv)


def quiet_build(root, readme):
    with contextlib.redirect_stdout(io.StringIO()):
        return build(root, readme=readme)


class BuildTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        shutil.copy(FIXTURES / "projects.toml", self.root / "projects.toml")
        shutil.copytree(FIXTURES / "writeups", self.root / "writeups")

    def test_writes_catalogue_and_writeup_pages(self):
        quiet_build(self.root, None)
        self.assertTrue((self.root / "projects.html").exists())
        self.assertTrue((self.root / "projects/alpha.html").exists())
        self.assertFalse((self.root / "projects/beta.html").exists())

    def test_removes_stale_pages(self):
        (self.root / "projects").mkdir()
        (self.root / "projects/old.html").write_text("stale")
        quiet_build(self.root, None)
        self.assertFalse((self.root / "projects/old.html").exists())

    def test_removes_page_of_project_whose_writeup_was_turned_off(self):
        # beta is in the TOML with writeup = false: an old page for it must go too.
        (self.root / "projects").mkdir()
        (self.root / "projects/beta.html").write_text("left over")
        quiet_build(self.root, None)
        self.assertFalse((self.root / "projects/beta.html").exists())

    def test_two_runs_are_byte_identical(self):
        quiet_build(self.root, None)
        first = (self.root / "projects.html").read_bytes(), (self.root / "projects/alpha.html").read_bytes()
        quiet_build(self.root, None)
        self.assertEqual(first, ((self.root / "projects.html").read_bytes(), (self.root / "projects/alpha.html").read_bytes()))

    def test_check_mode_exits_1_when_outputs_differ_and_0_when_current(self):
        self.assertEqual(quiet_main(["--root", str(self.root), "--check"]), 1)
        self.assertEqual(quiet_main(["--root", str(self.root)]), 0)
        self.assertEqual(quiet_main(["--root", str(self.root), "--check"]), 0)

    def test_check_mode_with_crlf_readme_does_not_rewrite_it(self):
        readme = self.root / "README.md"
        readme.write_bytes(b"# Me\r\n<!-- projects:start -->\r\n<!-- projects:end -->\r\n")
        quiet_main(["--root", str(self.root), "--readme", str(readme)])
        before = readme.read_bytes()
        self.assertIn(b"\r\n", before)
        self.assertEqual(quiet_main(["--root", str(self.root), "--readme", str(readme), "--check"]), 0)
        self.assertEqual(readme.read_bytes(), before)

    def test_stale_sweep_only_removes_stale_html_files(self):
        pages = self.root / "projects"
        (pages / "dir.html").mkdir(parents=True)
        (pages / "notes.txt").write_text("keep")
        (pages / "alpha.html").write_text("old alpha")
        (pages / "old.html").write_text("stale")
        (self.root / "other.html").write_text("outside")
        with contextlib.redirect_stderr(io.StringIO()) as err:
            self.assertEqual(main(["--root", str(self.root), "--check"]), 1)
        self.assertNotIn("dir.html", err.getvalue())
        quiet_build(self.root, None)
        self.assertTrue((pages / "dir.html").is_dir())
        self.assertTrue((pages / "notes.txt").exists())
        self.assertTrue((pages / "alpha.html").exists())
        self.assertTrue((self.root / "other.html").exists())
        self.assertFalse((pages / "old.html").exists())

    def test_validation_error_exits_2_with_message(self):
        (self.root / "projects.toml").write_text(BAD_STATUS_TOML)
        with contextlib.redirect_stderr(io.StringIO()) as err:
            self.assertEqual(main(["--root", str(self.root)]), 2)
        self.assertIn("status", err.getvalue())


if __name__ == "__main__":
    unittest.main()

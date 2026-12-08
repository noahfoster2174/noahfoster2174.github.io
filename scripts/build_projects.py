#!/usr/bin/env python3
"""Build the projects portfolio pages from projects.toml.

Reads projects.toml (one [[project]] table per project) and the optional
writeups/<slug>.md files. This module currently holds the data layer only:
it loads and validates the project list, failing loudly with ProjectsError
so a typo never ships as a half-rendered page.

Test locally: python3 -m unittest discover -s tests -v
"""
import re
import tomllib
from dataclasses import dataclass
from pathlib import Path

STATUS_LABELS = {
    "running": "Running",
    "building": "Building",
    "done": "Done",
    "paused": "Paused",
}
REQUIRED = ("slug", "name", "one_liner", "status", "started", "stack")
STARTED_RE = re.compile(r"^\d{4}-\d{2}$")


class ProjectsError(Exception):
    """Raised when projects.toml or its writeups fail validation."""


@dataclass(frozen=True)
class Project:
    slug: str
    name: str
    one_liner: str
    status: str
    started: str
    stack: tuple[str, ...]
    repo: str | None
    writeup: bool
    thumb: str | None
    featured: bool


def load_projects(toml_path: Path, writeups_dir: Path) -> list[Project]:
    with open(toml_path, "rb") as f:
        try:
            data = tomllib.load(f)
        except tomllib.TOMLDecodeError as e:
            raise ProjectsError(f"{toml_path}: invalid TOML: {e}") from e

    projects = []
    seen = set()
    for i, raw in enumerate(data.get("project", [])):
        label = raw.get("slug") or f"#{i + 1}"
        for key in REQUIRED:
            if key not in raw:
                raise ProjectsError(f"project {label}: missing required field '{key}'")
        slug = raw["slug"]
        if slug in seen:
            raise ProjectsError(f"duplicate slug '{slug}'")
        seen.add(slug)
        if raw["status"] not in STATUS_LABELS:
            raise ProjectsError(
                f"project {slug}: unknown status '{raw['status']}' "
                f"(expected one of {', '.join(STATUS_LABELS)})"
            )
        if not STARTED_RE.match(str(raw["started"])):
            raise ProjectsError(
                f"project {slug}: started '{raw['started']}' must look like YYYY-MM"
            )
        writeup = raw.get("writeup", False)
        if writeup:
            path = Path(writeups_dir) / f"{slug}.md"
            if not path.is_file():
                raise ProjectsError(f"project {slug}: writeup file not found: {path}")
        projects.append(
            Project(
                slug=slug,
                name=raw["name"],
                one_liner=raw["one_liner"],
                status=raw["status"],
                started=raw["started"],
                stack=tuple(raw["stack"]),
                repo=raw.get("repo"),
                writeup=writeup,
                thumb=raw.get("thumb"),
                featured=raw.get("featured", False),
            )
        )
    return projects

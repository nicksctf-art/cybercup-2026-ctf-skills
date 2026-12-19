"""Tests for build-index.py: frontmatter parsing and generated index files."""
import json
import shutil
import subprocess
import sys

import pytest

from conftest import load_script, REPO

bi = load_script("build-index.py")


@pytest.mark.parametrize("text, expected", [
    ('---\nname: ctf-x\ndescription: "Does X. Use when Y."\n---\nbody', ("ctf-x", "Does X. Use when Y.")),
    ("---\nname: ctf-y\ndescription: plain unquoted\n---\n", ("ctf-y", "plain unquoted")),
    ('---\nname: "quoted-name"\n---\n', ("quoted-name", "")),
    ("no frontmatter here", None),
])
def test_parse_frontmatter(text, expected):
    assert bi.parse_frontmatter(text) == expected


def test_truncate():
    assert bi.truncate("short") == "short"
    out = bi.truncate("x" * 200, 20)
    assert len(out) == 20 and out.endswith("…")


@pytest.fixture
def sandbox(tmp_path):
    """A throwaway copy of the script with two skills and three lessons."""
    shutil.copy(REPO / "build-index.py", tmp_path)
    (tmp_path / "README.md").write_text("---\nname: should-be-skipped\n---\n")
    (tmp_path / "image-stego.md").write_text('---\nname: ctf-image-stego\ndescription: "Stego."\n---\n')
    (tmp_path / "osint.md").write_text('---\nname: ctf-osint\ndescription: "OSINT."\n---\n')
    (tmp_path / "notes.md").write_text("no frontmatter, not a skill")
    j = tmp_path / "journal"
    j.mkdir()
    (j / "a.md").write_text("family: image-stego\ntitle: a\n")
    (j / "b.md").write_text("family: image-stego\ntitle: b\n")
    (j / "c.md").write_text("family: osint\ntitle: c\n")
    (j / "README.md").write_text("how to write lessons (no family field)\n")
    subprocess.run([sys.executable, str(tmp_path / "build-index.py")], check=True, capture_output=True)
    return tmp_path


def test_skills_json(sandbox):
    data = json.loads((sandbox / "claude-skills.json").read_text(encoding="utf-8"))
    names = [s["name"] for s in data["skills"]]
    assert names == ["ctf-image-stego", "ctf-osint"]   # sorted, README + notes skipped


def test_manifest_counts_lessons(sandbox):
    manifest = (sandbox / "MANIFEST.md").read_text(encoding="utf-8")
    assert "**2 skills · 3 recorded lessons**" in manifest
    assert "| `ctf-image-stego` | image-stego.md | 2 |" in manifest
    assert "| `ctf-osint` | osint.md | 1 |" in manifest


def test_committed_index_is_up_to_date(tmp_path):
    """MANIFEST.md / claude-skills.json in the repo must match a fresh rebuild."""
    for f in REPO.glob("*.md"):
        shutil.copy(f, tmp_path)
    shutil.copy(REPO / "build-index.py", tmp_path)
    if (REPO / "journal").is_dir():
        shutil.copytree(REPO / "journal", tmp_path / "journal")
    subprocess.run([sys.executable, str(tmp_path / "build-index.py")], check=True, capture_output=True)
    for name in ("MANIFEST.md", "claude-skills.json"):
        fresh = (tmp_path / name).read_text(encoding="utf-8")
        committed = (REPO / name).read_text(encoding="utf-8")
        assert fresh == committed, f"{name} is stale — run ./build-index.py"


def test_journal_readme_is_not_a_lesson(sandbox):
    # journal/README.md (created in the fixture) has no family line; add one that
    # mimics the real guide's example block and make sure it is still ignored.
    (sandbox / "journal" / "README.md").write_text("```\nfamily: osint\n```\n")
    subprocess.run([sys.executable, str(sandbox / "build-index.py")], check=True, capture_output=True)
    assert "**2 skills · 3 recorded lessons**" in (sandbox / "MANIFEST.md").read_text(encoding="utf-8")


def test_output_is_lf_only(sandbox):
    for name in ("MANIFEST.md", "claude-skills.json"):
        assert b"\r" not in (sandbox / name).read_bytes()

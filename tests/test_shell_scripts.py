"""Integration tests for ctf-learn.sh and ctf-sync.sh (need bash + git)."""
import shutil
import subprocess

import pytest

from conftest import REPO

BASH = shutil.which("bash")
pytestmark = pytest.mark.skipif(BASH is None, reason="bash not available")


def sh(cwd, *args, env_extra=None, check=True):
    import os
    env = {**os.environ, "CTF_DIR": str(cwd), **(env_extra or {})}
    return subprocess.run([BASH, *args], cwd=cwd, env=env, capture_output=True, text=True, check=check)


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout


@pytest.fixture
def ctf(tmp_path):
    for f in ("ctf-learn.sh", "ctf-sync.sh", "scrub.py", "build-index.py", "osint.md"):
        shutil.copy(REPO / f, tmp_path)
    git(tmp_path, "init", "-q", "-b", "main")
    git(tmp_path, "config", "user.email", "t@example.com")
    git(tmp_path, "config", "user.name", "t")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-qm", "init")
    return tmp_path


def test_learn_writes_lesson(ctf):
    sh(ctf, "ctf-learn.sh", "--family", "osint", "--title", "EXIF GPS -> map", "--note", "exiftool -n gave decimal coords")
    files = list((ctf / "journal").glob("*.md"))
    assert len(files) == 1 and files[0].name.endswith("-exif-gps-map.md")
    text = files[0].read_text()
    assert "family: osint" in text and "exiftool -n" in text


def test_learn_does_not_overwrite_same_title(ctf):
    for note in ("first", "second"):
        sh(ctf, "ctf-learn.sh", "--family", "osint", "--title", "same", "--note", note)
    names = sorted(p.name for p in (ctf / "journal").glob("*.md"))
    assert len(names) == 2
    assert any(n.endswith("-same.md") for n in names)
    assert any(n.endswith("-same-2.md") for n in names)


def test_sync_dry_run_leaves_no_commit(ctf):
    sh(ctf, "ctf-learn.sh", "--family", "osint", "--title", "t", "--note", "method only")
    before = git(ctf, "rev-parse", "HEAD")
    r = sh(ctf, "ctf-sync.sh", "--dry-run")
    assert "would commit" in r.stdout
    assert git(ctf, "rev-parse", "HEAD") == before          # no commit made
    assert git(ctf, "diff", "--cached", "--name-only") == ""  # nothing left staged


def test_sync_blocks_flag_before_commit(ctf):
    flag = "CYBERCUP" + "{l34k3d}"
    sh(ctf, "ctf-learn.sh", "--family", "osint", "--title", "oops", "--note", f"answer {flag}")
    before = git(ctf, "rev-parse", "HEAD")
    r = sh(ctf, "ctf-sync.sh", check=False)
    assert r.returncode != 0 and "BLOCKED" in r.stdout
    assert git(ctf, "rev-parse", "HEAD") == before

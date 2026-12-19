"""Tests for scrub.py — the guard that keeps flags and secrets out of the repo.

Fake secrets are assembled from pieces at runtime so this file never contains
a literal flag/key/token (and so scrub.py --all passes on its own test suite).
"""
import subprocess
import sys

import pytest

from conftest import load_script, REPO

scrub = load_script("scrub.py")

FAKE_FLAG = "CYBERCUP" + "{n0t_a_r3al_fl4g}"
FAKE_GH_TOKEN = "gh" + "p_" + "A1b2C3d4E5" * 4
FAKE_FINEGRAINED = "github" + "_pat_" + "11ABCDEFG0" * 3
FAKE_AWS = "AK" + "IA" + "ABCDEFGHIJKLMNOP"
FAKE_KEY = "-----BEGIN " + "RSA PRIVATE KEY-----"


def kinds(path, text, allow_flags=False):
    return [k for k, _ in scrub.scan_file(path, text, allow_flags)]


# --- detection -------------------------------------------------------------

@pytest.mark.parametrize("flag", [
    FAKE_FLAG,
    "flag" + "{hello_world}",
    "picoCTF" + "{b4s3_64_is_n0t_crypt0}",
    "HTB" + "{s0me-th1ng}",
])
def test_detects_flags(flag):
    assert kinds("journal/x.md", f"the answer was {flag} ok") == ["possible flag"]


@pytest.mark.parametrize("secret, kind", [
    (FAKE_GH_TOKEN, "possible token/secret"),
    (FAKE_FINEGRAINED, "possible token/secret"),
    (FAKE_AWS, "possible token/secret"),
    ('api_key = "' + "s3cr3tvalue123" + '"', "possible token/secret"),
    (FAKE_KEY, "private key block"),
])
def test_detects_secrets(secret, kind):
    assert kind in kinds("journal/x.md", secret)


# --- things that must NOT be flagged --------------------------------------

@pytest.mark.parametrize("text", [
    "Flags look like word{...} in this event.",       # placeholder ellipsis
    "python dict: {'a': 1}",                           # no prefix word
    "f{}",                                             # too short
    "use ${HOME}/ctf for the repo",                    # shell var, prefix too short
    "-----BEGIN PUBLIC KEY-----",                      # public keys are fine
])
def test_ignores_benign_text(text):
    assert kinds("journal/x.md", text) == []


def test_allow_flags_skips_only_flags():
    text = f"{FAKE_FLAG}\n{FAKE_KEY}"
    assert kinds("journal/x.md", text, allow_flags=True) == ["private key block"]


def test_allowlisted_file_still_checked_for_secrets():
    # README.md may *describe* flag formats, but must never hold a real key.
    text = f"{FAKE_FLAG}\n{FAKE_GH_TOKEN}"
    assert kinds("README.md", text) == ["possible token/secret"]


def test_allowlist_is_exact_path_not_basename():
    # journal/README.md is not the root README and gets the full scan.
    assert kinds("journal/README.md", FAKE_FLAG) == ["possible flag"]


def test_check_reports_and_returns_status():
    files = {"a.md": "clean text", "b.md": FAKE_FLAG}
    lines = []
    assert scrub.check(files, files.__getitem__, out=lines.append) is True
    assert len(lines) == 1 and "b.md" in lines[0]
    assert scrub.check({"a.md": "x"}, {"a.md": "x"}.__getitem__, out=lines.append) is False


# --- end-to-end against a real git staging area ---------------------------

def _git(cwd, *args):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)


@pytest.fixture
def repo(tmp_path):
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "config", "user.email", "t@example.com")
    _git(tmp_path, "config", "user.name", "t")
    return tmp_path


def run_scrub(cwd, *args):
    return subprocess.run([sys.executable, str(REPO / "scrub.py"), *args],
                          cwd=cwd, capture_output=True, text=True)


def test_e2e_blocks_staged_flag(repo):
    (repo / "lesson.md").write_text(f"solved it: {FAKE_FLAG}\n")
    _git(repo, "add", "lesson.md")
    r = run_scrub(repo)
    assert r.returncode == 1 and "BLOCKED" in r.stdout


def test_e2e_dry_run_never_blocks(repo):
    (repo / "lesson.md").write_text(f"{FAKE_FLAG}\n")
    _git(repo, "add", "lesson.md")
    r = run_scrub(repo, "--dry-run")
    assert r.returncode == 0 and "BLOCKED" in r.stdout


def test_e2e_rename_with_flag_is_caught(repo):
    # A renamed file is status R in git; it must still be scanned.
    (repo / "old.md").write_text("line one\nline two\nline three\n")
    _git(repo, "add", "old.md")
    _git(repo, "commit", "-qm", "init")
    _git(repo, "mv", "old.md", "new.md")
    (repo / "new.md").write_text(f"line one\nline two\nline three\n{FAKE_FLAG}\n")
    _git(repo, "add", "new.md")
    r = run_scrub(repo)
    assert r.returncode == 1 and "new.md" in r.stdout


def test_e2e_clean_stage_passes(repo):
    (repo / "lesson.md").write_text("Used zsteg -a on the PNG; LSB plane held the text.\n")
    _git(repo, "add", "lesson.md")
    r = run_scrub(repo)
    assert r.returncode == 0 and "clean" in r.stdout


def test_e2e_outside_git_fails_closed(tmp_path):
    r = run_scrub(tmp_path)
    assert r.returncode == 1


def test_this_repo_is_clean():
    """The repo itself must pass its own guard."""
    r = run_scrub(REPO, "--all")
    assert r.returncode == 0, r.stdout

#!/usr/bin/env python3
"""
scrub.py — safety net for the self-learning loop.

Scans files for anything that looks like a competition flag, a private key,
or an API token, and refuses to let ctf-sync.sh push if it finds one.
Journal entries and skill files should record *methods*, never answers/secrets.

Usage:
    ./scrub.py                 # scan the git staging area, exit 1 if unsafe
    ./scrub.py --all           # scan every tracked file in the working tree (used by CI)
    ./scrub.py --dry-run       # scan and report only, always exit 0
    ./scrub.py --allow-flags   # skip the flag check (NOT recommended mid-event)
"""
import re
import subprocess
import sys
from pathlib import Path

# Common CTF flag wrappers: flag{...}, CTF{...}, CYBERCUP{...}, word_word{...}
# Require at least one alphanumeric char inside the braces so illustrative
# placeholders like `word{...}` (literal ellipsis) don't false-positive.
FLAG_RE = re.compile(r"\b[A-Za-z][A-Za-z0-9_\-]{2,30}\{(?=[^{}\n]*[A-Za-z0-9])[^{}\n]{3,200}\}")

PRIVATE_KEY_RE = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")

# Loose patterns for common token/secret shapes (GitHub PAT, AWS key, generic
# high-entropy "token"/"secret"/"api_key" assignments). False positives are
# expected and fine — this errs toward blocking.
TOKEN_PATTERNS = [
    re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"),           # GitHub tokens
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),          # GitHub fine-grained PAT
    re.compile(r"AKIA[0-9A-Z]{16}"),                      # AWS access key id
    re.compile(r"(?i)(api[_-]?key|secret|token|password)\s*[:=]\s*['\"][^'\"\s]{8,}['\"]"),
]

# Files that intentionally document the flag FORMAT (e.g. an illustrative
# "don't do this" example) rather than a real answer. Reviewed by hand — keep
# this list short and deliberate. These files skip ONLY the flag check; they
# are still scanned for private keys and tokens.
FLAG_ALLOWLIST = {
    "scrub.py",           # contains the patterns above as source code
    "ctf-triage.md",      # flag-format recognition table
    "self-learning.md",   # golden-rule "Bad:" example
    "README.md",          # references the flag format in prose
}


def _git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def staged_files():
    # ACMR: added, copied, modified, renamed — a rename must not dodge the scan.
    out = _git("diff", "--cached", "--name-only", "--diff-filter=ACMR")
    return [f for f in out.splitlines() if f.strip()]


def staged_content(path):
    return _git("show", f":{path}")


def tracked_files():
    return [f for f in _git("ls-files").splitlines() if f.strip()]


def worktree_content(path):
    return Path(path).read_text(encoding="utf-8", errors="replace")


def scan_file(path, text, allow_flags):
    """Return a list of (kind, snippet) hits for one file's text."""
    hits = []
    if not allow_flags and path not in FLAG_ALLOWLIST:
        for m in FLAG_RE.finditer(text):
            hits.append(("possible flag", m.group(0)))
    for m in PRIVATE_KEY_RE.finditer(text):
        hits.append(("private key block", m.group(0)))
    for pat in TOKEN_PATTERNS:
        for m in pat.finditer(text):
            hits.append(("possible token/secret", m.group(0)[:60]))
    return hits


def check(files, read, allow_flags=False, out=print):
    """Scan `files` using `read(path) -> str`. Returns True if anything was found."""
    problems = False
    for f in files:
        for kind, snippet in scan_file(f, read(f), allow_flags):
            problems = True
            out(f"BLOCKED [{kind}] {f}: {snippet}")
    return problems


def main(argv):
    dry_run = "--dry-run" in argv
    allow_flags = "--allow-flags" in argv
    scan_all = "--all" in argv

    try:
        if scan_all:
            files, read = tracked_files(), worktree_content
        else:
            files, read = staged_files(), staged_content
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("scrub.py: not a git repo (or git missing) — refusing to vouch for anything.",
              file=sys.stderr)
        return 0 if dry_run else 1

    problems = check(files, read, allow_flags)

    if problems:
        print()
        if dry_run:
            print("scrub.py: issues found above (--dry-run, not blocking).")
            return 0
        print("scrub.py: refusing to push. Remove flags/secrets, keep methods only.")
        print("Use --allow-flags to override (do NOT do this mid-event).")
        return 1

    print(f"scrub.py: {len(files)} file(s) clean.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

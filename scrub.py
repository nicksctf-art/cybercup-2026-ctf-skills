#!/usr/bin/env python3
"""
scrub.py — safety net for the self-learning loop.

Scans staged files (git diff --cached) for anything that looks like a
competition flag, a private key, or an API token, and refuses to let
ctf-sync.sh push if it finds one. Journal entries and skill files should
record *methods*, never answers/secrets.

Usage:
    ./scrub.py            # scan the current git staging area, exit 1 if unsafe
    ./scrub.py --dry-run  # scan and report only, always exit 0
    ./scrub.py --allow-flags   # skip the flag check (NOT recommended mid-event)
"""
import re
import subprocess
import sys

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
    re.compile(r"AKIA[0-9A-Z]{16}"),                      # AWS access key id
    re.compile(r"(?i)(api[_-]?key|secret|token|password)\s*[:=]\s*['\"][^'\"\s]{8,}['\"]"),
]

# Files that intentionally document the flag FORMAT (e.g. `flag{...}`,
# `CYBERCUP{s3cr3t}` as an illustrative "don't do this" example) rather than
# a real answer. Reviewed by hand — keep this list short and deliberate.
ALLOWLIST_FILES = {
    "scrub.py",           # contains the patterns above as source code
    "ctf-triage.md",      # flag-format recognition table
    "self-learning.md",   # "Bad: CYBERCUP{s3cr3t}" golden-rule example
    "README.md",          # references the flag format in prose
}


def staged_files():
    out = subprocess.run(
        ["git", "diff", "--cached", "--name-only", "--diff-filter=ACM"],
        capture_output=True, text=True, check=True,
    )
    return [f for f in out.stdout.splitlines() if f.strip()]


def staged_content(path):
    out = subprocess.run(["git", "show", f":{path}"], capture_output=True, text=True)
    return out.stdout


def scan_file(path, text, allow_flags):
    hits = []
    if not allow_flags:
        for m in FLAG_RE.finditer(text):
            hits.append(("possible flag", m.group(0)))
    for m in PRIVATE_KEY_RE.finditer(text):
        hits.append(("private key block", m.group(0)))
    for pat in TOKEN_PATTERNS:
        for m in pat.finditer(text):
            hits.append(("possible token/secret", m.group(0)[:60]))
    return hits


def main(argv):
    dry_run = "--dry-run" in argv
    allow_flags = "--allow-flags" in argv

    try:
        files = staged_files()
    except subprocess.CalledProcessError:
        print("scrub.py: not a git repo, or nothing staged.", file=sys.stderr)
        return 0

    problems = False
    for f in files:
        if f in ALLOWLIST_FILES:
            continue
        text = staged_content(f)
        hits = scan_file(f, text, allow_flags)
        for kind, snippet in hits:
            problems = True
            print(f"BLOCKED [{kind}] {f}: {snippet}")

    if problems:
        print()
        if dry_run:
            print("scrub.py: issues found above (--dry-run, not blocking).")
            return 0
        print("scrub.py: refusing to push. Remove flags/secrets, keep methods only.")
        print("Use --allow-flags to override (do NOT do this mid-event).")
        return 1

    print(f"scrub.py: {len(files)} staged file(s) clean.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

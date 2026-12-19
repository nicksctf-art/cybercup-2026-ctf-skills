#!/usr/bin/env bash
# ctf-sync.sh — scrub -> rebuild index -> commit -> push.
#
# Usage:
#   ./ctf-sync.sh              # scrub, rebuild MANIFEST/claude-skills.json, commit, push
#   ./ctf-sync.sh --dry-run    # do everything except the actual network push
set -euo pipefail

CTF_DIR="${CTF_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}"
CTF_BRANCH="${CTF_BRANCH:-main}"
DRY_RUN=0
[[ "${1:-}" == "--dry-run" ]] && DRY_RUN=1

cd "$CTF_DIR"

# Find a working Python 3. On Windows, `python3` may be a Store stub that
# exists on PATH but does not run, so test each candidate instead of trusting PATH.
PY="${PYTHON:-}"
if [[ -z "$PY" ]]; then
  for cand in python3 python; do
    if "$cand" -c 'import sys; sys.exit(sys.version_info[0] != 3)' >/dev/null 2>&1; then
      PY="$cand"; break
    fi
  done
fi
[[ -n "$PY" ]] || { echo "ctf-sync: no working Python 3 found (set PYTHON=...)" >&2; exit 1; }

echo "== ctf-sync: rebuilding index =="
"$PY" ./build-index.py

echo "== ctf-sync: staging =="
git add -A

if git diff --cached --quiet; then
  echo "Nothing staged — nothing to sync."
  exit 0
fi

echo "== ctf-sync: scrubbing staged changes =="
if [[ $DRY_RUN -eq 1 ]]; then
  "$PY" ./scrub.py --dry-run
else
  "$PY" ./scrub.py
fi

if [[ $DRY_RUN -eq 1 ]]; then
  echo "== ctf-sync: --dry-run, would commit and push these changes to origin/$CTF_BRANCH =="
  git diff --cached --stat
  git reset -q   # unstage again: a dry run must leave no trace
  exit 0
fi

echo "== ctf-sync: committing =="
MSG="${CTF_SYNC_MSG:-sync: journal + index update ($(date -u +%Y-%m-%dT%H:%M:%SZ))}"
git commit -m "$MSG"

echo "== ctf-sync: pushing =="
git push origin "$CTF_BRANCH"
echo "Done."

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

echo "== ctf-sync: rebuilding index =="
python3 ./build-index.py

echo "== ctf-sync: staging =="
git add -A

if git diff --cached --quiet; then
  echo "Nothing staged — nothing to sync."
  exit 0
fi

echo "== ctf-sync: scrubbing staged changes =="
if [[ $DRY_RUN -eq 1 ]]; then
  python3 ./scrub.py --dry-run
else
  python3 ./scrub.py
fi

echo "== ctf-sync: committing =="
MSG="${CTF_SYNC_MSG:-sync: journal + index update ($(date -u +%Y-%m-%dT%H:%M:%SZ))}"
git commit -m "$MSG"

if [[ $DRY_RUN -eq 1 ]]; then
  echo "== ctf-sync: --dry-run, not pushing. Would run: git push origin $CTF_BRANCH =="
  exit 0
fi

echo "== ctf-sync: pushing =="
git push origin "$CTF_BRANCH"
echo "Done."

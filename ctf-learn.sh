#!/usr/bin/env bash
# ctf-learn.sh — record a method lesson to journal/ (local only, no network).
#
# Usage:
#   ./ctf-learn.sh                                    # interactive, opens $EDITOR
#   ./ctf-learn.sh --family <slug> --title "..." --note "..."   # non-interactive
#
# <slug> should match a skill file's stem, e.g. image-stego, encodings,
# ctf-triage, web-exploitation. See README.md "The nine families".
set -euo pipefail

CTF_DIR="${CTF_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}"
EDITOR="${EDITOR:-nano}"
JOURNAL_DIR="$CTF_DIR/journal"
mkdir -p "$JOURNAL_DIR"

FAMILY=""
TITLE=""
NOTE=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --family) FAMILY="$2"; shift 2 ;;
    --title)  TITLE="$2"; shift 2 ;;
    --note)   NOTE="$2"; shift 2 ;;
    -h|--help)
      grep '^#' "$0" | sed 's/^# \{0,1\}//'
      exit 0 ;;
    *) echo "Unknown arg: $1" >&2; exit 1 ;;
  esac
done

slugify() {
  echo "$1" | tr '[:upper:]' '[:lower:]' | sed -E 's/[^a-z0-9]+/-/g; s/^-+|-+$//g'
}

DATE="$(date +%Y-%m-%d)"

# Never clobber an existing lesson: add -2, -3, ... if the name is taken.
unique_path() {
  local base="$1" path="$1.md" n=2
  while [[ -e "$path" ]]; do path="${base}-${n}.md"; n=$((n + 1)); done
  echo "$path"
}

if [[ -z "$FAMILY" || -z "$TITLE" ]]; then
  # Interactive mode: build a templated lesson and hand it to $EDITOR.
  TMP="$(mktemp)"
  cat > "$TMP" <<EOF
family: REPLACE_WITH_SLUG   # e.g. image-stego, encodings, web-exploitation
title: REPLACE_WITH_TITLE
date: $DATE

## What happened

## Technique / commands that worked

## Gotcha for next time
EOF
  "$EDITOR" "$TMP"
  FAMILY="$(grep -m1 '^family:' "$TMP" | sed 's/^family:\s*//' | awk '{print $1}')"
  TITLE="$(grep -m1 '^title:' "$TMP" | sed 's/^title:\s*//')"
  if [[ -z "$FAMILY" || -z "$TITLE" || "$FAMILY" == REPLACE_WITH_SLUG || "$TITLE" == REPLACE_WITH_TITLE ]]; then
    rm -f "$TMP"
    echo "Lesson not saved: fill in family and title." >&2
    exit 1
  fi
  SLUG="$(slugify "$TITLE")"
  OUT="$(unique_path "$JOURNAL_DIR/${DATE}-${SLUG}")"
  mv "$TMP" "$OUT"
else
  SLUG="$(slugify "$TITLE")"
  OUT="$(unique_path "$JOURNAL_DIR/${DATE}-${SLUG}")"
  {
    echo "family: $FAMILY"
    echo "title: $TITLE"
    echo "date: $DATE"
    echo
    echo "## Note"
    echo
    echo "$NOTE"
  } > "$OUT"
fi

echo "Lesson recorded (local only): $OUT"
echo "Reminder: methods only, never a real flag/password/key/token."

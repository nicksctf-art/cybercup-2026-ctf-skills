# Quickstart — match-day VM setup

The fast path from a fresh VM to solving flags with Claude Code, self-learning included.

## 1. Clone
```bash
git clone https://github.com/nicksctf-art/cybercup-2026-ctf-skills ctf
cd ctf
```
Public repo, so cloning needs **no auth**.

## 2. Make the scripts runnable
```bash
chmod +x ctf-learn.sh ctf-sync.sh scrub.py build-index.py
```

## 3. Open Claude Code in this folder and just tell it what you're doing
No need to paste files in manually — Claude Code reads them as it needs them. Something like:

> We're doing CyberCup 2026. Use `ctf-triage.md` to classify each flag, then jump to the matching playbook (`encodings.md`, `image-stego.md`, etc.).

`MANIFEST.md` is the index if it needs an overview of what's available.

## Self-learning — fully local, no GitHub needed

The learning loop does **not** require pushing back to this repo. Everything below runs
on the VM only, no network, no auth:

```bash
./ctf-learn.sh --family image-stego --title "wrong PNG dims hide rows" --note "fixed IHDR width in hex, rows appeared"
./build-index.py     # optional: refreshes MANIFEST.md's lesson counts locally
```

That's it — the lesson lives in `journal/` on the VM. Claude Code already has file access
to the whole repo, so just tell it to check `journal/` (or a specific family's notes)
before tackling the next flag in that family, and it'll pick up what it learned earlier
in the same session. No sync step required.

`ctf-sync.sh` (scrub → commit → push) is there **only if** you later want to publish
methodology back to GitHub — entirely optional, skip it if you don't need it.

## TL;DR
Clone → `chmod` → open Claude Code in the folder → solve → `./ctf-learn.sh` after each
win or dead end → Claude reads `journal/` as you go. Push is optional.

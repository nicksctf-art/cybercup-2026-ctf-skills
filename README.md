# CyberCup 2026 — CTF Solver Skills

A set of Claude-skill-style playbooks for **CyberCup 2026** (10 operations × 10 flags,
~30-minute matches, on the "Stalli Linux" toolbox). Each file is a `SKILL.md`-style
playbook: YAML frontmatter (`name` + `description`) followed by a practical body.

## How to use during a match

1. **Start with `ctf-triage.md`** — classify the puzzle *before* solving. Most lost time is
   spent solving the wrong puzzle type.
2. Jump to the matching family playbook below.
3. Each playbook lists **recognition patterns → tools → commands → gotchas**, ordered
   fastest-first so you can chain quick wins in a 30-minute window.

## The nine families

| File | Family | Recognise it by |
|------|--------|-----------------|
| `encodings.md` | Encodings | Base64 `=` padding, hex `0x`, all 0/1, `%20`, all-caps A–Z2–7 |
| `classical-ciphers.md` | Classical ciphers | Readable-length gibberish, letter-only, ROT/shift feel |
| `cryptography.md` | Modern crypto | Keys, `-----BEGIN`, RSA `n`/`e`, XOR, hashes |
| `image-stego.md` | Image analysis | PNG/JPG with "look closer" hints |
| `document-inspection.md` | Documents | PDF/DOCX/XLSX, metadata, hidden layers |
| `audio-signals.md` | Audio signals | WAV/MP3, "listen"/"tone"/"spectrogram" |
| `file-forensics.md` | File forensics | Unknown/corrupt files, archives, disk/pcap dumps |
| `osint.md` | OSINT | A name, handle, photo, place, or "who/where" |
| `web-exploitation.md` | Web | A URL, login, params, cookies, robots.txt |

## Rules of engagement (from the handbook)

- The answer is **always reachable** with the provided tools — no external brute-forcing needed.
- Read the prompt **twice**. Flag format hints are usually in the text.
- Difficulty tiers: **Academy** (single step) → **Professional** → **World Class** (multi-step chains).
- When stuck for >5 min on one flag, note it and move on; come back with fresh eyes.

## Self-learning loop (clone → solve → teach itself)

This set improves itself between matches. See **`self-learning.md`** for the full protocol.

```
clone/pull repo  ->  skills auto-load  ->  solve puzzle
      ^                                          |
      |                                          v
   git push  <-  scrub (no flags/secrets)  <-  record lesson
```

- **Record a lesson** (local, no network): `./ctf-learn.sh` — writes a METHOD note to `journal/`.
- **Sync it back** (scrub → index → push): `./ctf-sync.sh` (add `--dry-run` to preview).
- **Index auto-rebuilds**: `./build-index.py` regenerates `MANIFEST.md` + `claude-skills.json`
  from every file's YAML frontmatter plus the `journal/` lesson count. `ctf-sync.sh` calls it
  automatically before every push.

> **Safety — methods, not answers.** `scrub.py` blocks any commit containing a flag
> (`word{...}`), private key, or API token. Publishing real flags to a public repo mid-event
> is a rules violation and irreversible. During a live event, prefer a **private** repo and
> only publish methodology afterwards.

### VM bootstrap
```bash
# once per VM
git clone <your-repo-url> ctf && cd ctf
export CTF_DIR="$PWD" CTF_BRANCH=main
chmod +x ctf-learn.sh ctf-sync.sh scrub.py build-index.py
git config user.name "ctf-agent"; git config user.email "ctf-agent@local"
# auth for push: gh auth login   (or a PAT in the remote URL / credential helper)

# each match
git pull --rebase        # get the latest lessons
# ... solve, then:
./ctf-learn.sh --family <family> --title "..." --note "..."
./ctf-sync.sh              # scrubbed push back
```

## Files at a glance
- `ctf-learn.sh` — record a method lesson locally
- `ctf-sync.sh` — scrub + rebuild index + commit + push
- `scrub.py` — flag/secret guard (blocks unsafe pushes)
- `build-index.py` — regenerate `MANIFEST.md` + `claude-skills.json`

## Ethics / scope

These notes are for authorized CTF competition play only. Techniques target the
challenge environment provided by the organizers — not third-party systems. The
self-learning loop is deliberately built to share *methodology*, never competition answers.

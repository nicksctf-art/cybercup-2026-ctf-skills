---
name: ctf-self-learning
description: "Self-improvement protocol for the CTF skill set. Tells Claude WHEN and HOW to capture a new technique, tool, or pattern it discovers while solving, record it as a reusable method lesson, and sync it back to the shared repo so the next VM clone is smarter. Use after solving a flag, discovering a tool/trick, or hitting (and escaping) a dead end. NEVER records actual flags or secrets — methods only."
---

# Self-learning loop

This skill set improves itself. Each match, the agent records *how* it solved things
(methods, tool invocations, recognition patterns) and pushes those lessons back to the
shared repo. On the next VM, `git pull` makes the whole set smarter.

```
clone/pull repo  ->  skills auto-load  ->  solve puzzle
      ^                                          |
      |                                          v
   git push  <-  scrub (no flags/secrets)  <-  record lesson
```

## GOLDEN RULE — methods, never answers
**Never** write a real flag, password, key, token, or challenge-specific secret into any
file that will be committed. Record the *technique* that produced it. The sync scripts
enforce this with a scrubber, but you are the first line of defence:

- Bad:  `The flag was CYBERCUP{s3cr3t}`
- Good: `Op3 flag was a spectrogram-hidden string; sox spectrogram revealed it near 15kHz.`

## When to record a lesson
Record after any of these:
- You solved a flag with a technique/tool combo not already well covered.
- A tool flag/one-liner worked and you want it next time.
- You mis-classified a puzzle and learned a better tell → improve `ctf-triage.md`.
- A dead end you want to warn future-you about ("tried X, wasted 10 min, do Y instead").

## How to record (local, always safe)
```bash
cd "$CTF_DIR"                       # the cloned repo root
./ctf-learn.sh                      # opens a templated lesson in $EDITOR
# or non-interactive:
./ctf-learn.sh --family image-stego \
  --title "wrong PNG dimensions hide pixel rows" \
  --note "pngcheck flagged bad IHDR; fixing width in hex revealed text rows"
```
Lessons land in `journal/YYYY-MM-DD-<slug>.md`. This never touches the network.

## Promoting a lesson into a family skill
If a lesson is broadly useful, fold it into the matching family file
(`encodings.md`, `image-stego.md`, …) under a `## Field notes` section, then let the
index rebuild (`./build-index.py`). Keep the family files curated; the journal is the raw stream.

## Syncing back to the repo (network + scrub)
```bash
./ctf-sync.sh                       # scrub -> rebuild index -> commit -> push
./ctf-sync.sh --dry-run             # scrub + show what WOULD push, no network
```
- The scrubber (`scrub.py`) scans every staged file and **aborts** on anything that
  looks like a flag (`word{...}`), private key, or API token.
- `--allow-flags` exists but should essentially never be used during a live event.
- Requires a writable `origin` remote configured in the VM (see README "VM bootstrap").

## Configuration (env)
| Var | Meaning | Default |
|-----|---------|---------|
| `CTF_DIR` | repo root | current dir |
| `CTF_BRANCH` | branch to push | `main` |
| `EDITOR` | editor for interactive learn | `nano` |

## Etiquette / safety
- Confirm your CTF's rules permit sharing *methodology* publicly (most do; sharing *flags*
  never is). When unsure, keep the repo **private** and only publish after the event.
- The loop is designed so a leaked commit exposes technique, not competition answers.

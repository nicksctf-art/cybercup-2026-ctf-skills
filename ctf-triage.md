---
name: ctf-triage
description: "First-response triage skill for CTF puzzles. Classifies an unknown artifact (string, file, URL, image, audio) into the correct puzzle family before solving, so you don't waste a 30-minute match on the wrong technique. Use this FIRST on every flag: it maps recognition patterns to the right family playbook (encodings, classical ciphers, cryptography, image/stego, documents, audio, file forensics, OSINT, web)."
---

# CTF Triage — classify before you solve

> The single biggest time sink in a timed CTF is solving the wrong puzzle type.
> Spend 30 seconds classifying. The prompt text almost always tells you the family.

## Step 0 — Read the prompt twice
- Note any **flag format** (`CTF{...}`, `flag{...}`, `CYBERCUP{...}`) — tells you what "done" looks like.
- Note verbs: *decode, decrypt, listen, look closer, find, who, where, extract, recover*.
- Note attachments: string? file? image? audio? URL?

## Step 1 — If it's a raw string, run the ladder

```bash
# Save the string, then inspect
echo -n "STRING" > s.txt
file s.txt; wc -c s.txt
# CyberChef "Magic" is the fastest first pass if the GUI is available.
```

Character-set fingerprint → family:

| You see | Likely | Go to |
|---------|--------|-------|
| `A–Z a–z 0–9 + /` ending in `=`/`==` | Base64 | `encodings.md` |
| `A–Z2–7`, maybe `=` padding, all caps | Base32 | `encodings.md` |
| Only `0–9 a–f` (even length) | Hex | `encodings.md` |
| Only `0` and `1`, groups of 8 | Binary | `encodings.md` |
| `%` + 2 hex chars repeated | URL-encoding | `encodings.md` |
| `&#...;` / `&amp;` | HTML entities | `encodings.md` |
| `.-` dots/dashes/spaces | Morse | `encodings.md` |
| Letters only, word-length gibberish | Caesar/Vigenère/substitution | `classical-ciphers.md` |
| Hash-length hex (32/40/64) | MD5/SHA | `cryptography.md` |
| `-----BEGIN ...-----` | Key/cert/PEM | `cryptography.md` |
| Big integers `n=`, `e=`, `c=` | RSA | `cryptography.md` |

## Step 2 — If it's a file, always `file` + `strings` + `binwalk` first

```bash
file mystery.*                 # true type (ignore the extension — it lies in CTFs)
xxd mystery.* | head           # magic bytes (see file-forensics.md table)
strings -n 6 mystery.* | less  # human-readable text, flags, hints
binwalk mystery.*              # embedded/appended files
exiftool mystery.*             # metadata (author, GPS, comments, software)
```

- Image type → `image-stego.md`
- PDF/Office/text doc → `document-inspection.md`
- WAV/MP3/OGG/FLAC → `audio-signals.md`
- Zip/tar/gz/7z, disk image, `.pcap` → `file-forensics.md`
- Truly unknown / corrupt header → `file-forensics.md`

## Step 3 — If it's a URL → `web-exploitation.md`
## Step 4 — If it's a person/handle/photo/place → `osint.md`

## Layered puzzles (Professional / World Class tier)
Flags often **chain**: decode → get a file → stego → get a cipher → decrypt → flag.
After every step ask: *"Is this the flag, or the input to the next step?"*
Keep intermediate outputs in files (`step1.out`, `step2.bin`) so you can backtrack.

## Universal quick wins to try early
- `strings` the artifact — flags are often sitting in plaintext.
- Paste any string into **CyberChef → Magic** / **Detect** for auto-detection.
- `exiftool` everything with a header — comments/metadata hide flags constantly.
- Search the prompt's unusual phrases verbatim (OSINT flags reward literal searches).

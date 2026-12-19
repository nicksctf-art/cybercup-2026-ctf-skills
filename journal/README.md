# journal/

Raw stream of method lessons written by `../ctf-learn.sh`. One file per lesson,
named `YYYY-MM-DD-<slug>.md`, with a `family:` line that `build-index.py` uses for
the per-skill lesson counts in `MANIFEST.md`.

A good lesson is short and reusable:

```
family: image-stego
title: wrong PNG dimensions hide pixel rows
date: 2026-07-20

## What happened
Image looked cropped; pngcheck reported a CRC error on IHDR.

## Technique / commands that worked
Brute-forced the height until the IHDR CRC matched, patched it with a hex editor;
the extra rows contained the text.

## Gotcha for next time
Run pngcheck before stego tools: a CRC mismatch means the header was edited.
```

**Methods, never answers.** No flags, passwords, keys or tokens. `scrub.py` blocks
them at sync time, and CI runs `scrub.py --all` on every push.

Lessons that keep coming up get promoted into the matching family playbook under
`## Field notes`.

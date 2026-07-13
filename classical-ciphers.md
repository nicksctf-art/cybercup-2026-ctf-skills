---
name: ctf-classical-ciphers
description: "CTF classical cipher skill. Identifies and breaks pre-modern ciphers: Caesar/ROT shifts, Vigenère, monoalphabetic substitution, Atbash, affine, XOR-with-short-key, rail fence and columnar transposition, Playfair, Bacon, polybius/ADFGVX, and keyword ciphers. Use when a flag is letter-heavy gibberish of roughly natural word length and the prompt says decrypt/cipher/key rather than decode."
---

# Classical ciphers — substitution & transposition

If it's letters (not a limited encoding charset) and reads like scrambled English of
natural length, it's a classical cipher. Frequency analysis + automated solvers win here.

## Identify first
- **All caps, spaces preserved, shift feel** → Caesar/ROT (try all 25).
- **Letters only, repeating key vibe** → Vigenère.
- **Same length as plaintext, letters rearranged** → transposition (rail fence / columnar).
- **`A`/`B` groups of 5** → Bacon.
- **Pairs of digits 11–55** → Polybius square.
- **Letter freq flat (not English)** → substitution/Vigenère; run analysis.

Best all-in-one identifier: **dCode.fr cipher identifier**, **CyberChef**, and `quipqiup` for substitution.

## Caesar / ROT — brute all shifts
```bash
python3 - <<'PY'
ct = "WKLV LV D WHVW"
for k in range(26):
    print(k, ''.join(chr((ord(c)-65-k)%26+65) if c.isalpha() else c for c in ct.upper()))
PY
```
- Atbash = mirror alphabet: `tr 'A-Za-z' 'Z-Az-a'`.
- ROT47 covers punctuation (`!`–`~`) — see `encodings.md`.

## Vigenère — find key length then solve
```bash
# If key unknown: use online 'Vigenere automatic solver' (dCode) or:
python3 - <<'PY'
# Requires: pip install pycipher  (or use dCode). Known-key decrypt:
def vig_dec(ct,key):
    key=key.upper(); out=[]; ki=0
    for c in ct:
        if c.isalpha():
            out.append(chr((ord(c.upper())-65-(ord(key[ki%len(key)])-65))%26+65)); ki+=1
        else: out.append(c)
    return ''.join(out)
print(vig_dec("LXFOPVEFRNHR","LEMON"))
PY
```
- **Kasiski / Index of Coincidence** to guess key length; dCode does this automatically.
- Crib-drag if you know a plaintext fragment (e.g. the flag prefix).

## Substitution (monoalphabetic)
- Paste ciphertext into **quipqiup.com** — solves English substitution in seconds.
- Or frequency analysis: most common letter ≈ E, then T A O I N.

## Transposition
```bash
# Rail fence: try rails 2..10 (use CyberChef "Rail Fence Cipher Decode")
# Columnar: needs key/column count — try small factors of the length.
```

## XOR with short/repeating key (bridges to crypto)
```bash
# Single-byte XOR brute
python3 - <<'PY'
data = bytes.fromhex("1b37373331")   # or open('f','rb').read()
for k in range(256):
    out = bytes(b ^ k for b in data)
    if all(32<=c<127 for c in out): print(k, out)
PY
```
- Repeating-key XOR: use `xortool` (`xortool -c 20 file`) to guess key length + key.

## Other schemes
- **Bacon:** 5-symbol groups (A/B or two typefaces/cases) → 5-bit → letter. CyberChef "Bacon".
- **Polybius / ADFGVX:** digit pairs or letters A,D,F,G,V,X → dCode.
- **Playfair / Bifid:** digraph ciphers → dCode with the keyword.
- **Keyword substitution:** dCode "keyword cipher" if a keyword is hinted.

## Gotchas
- Preserve the flag's known prefix as a crib to confirm the right shift/key.
- Numbers/symbols in the flag usually pass through unchanged — align on those.
- If letter frequency is *perfectly flat*, suspect XOR/OTP, not substitution → `cryptography.md`.

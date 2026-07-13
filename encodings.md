---
name: ctf-encodings
description: "CTF encoding/decoding skill. Recognises and reverses data encodings (not encryption): Base64/Base32/Base58/Base85, hex, binary, decimal, octal, URL-encoding, HTML entities, Morse, Baudot, Braille, ROT13/ROT47, and multi-layer 'decode until readable' chains. Use when a flag is an opaque string made of a limited character set, or the prompt says decode/convert/translate rather than decrypt."
---

# Encodings — reversible transforms (no key needed)

Encoding ≠ encryption: no secret required, just recognise the scheme and reverse it.

## Recognition cheat-sheet
| Pattern | Encoding |
|---------|----------|
| `A-Za-z0-9+/` + `=` padding | **Base64** |
| `A-Za-z0-9-_` (no `+/`) | Base64 **URL-safe** |
| `A-Z2-7` uppercase + `=` | **Base32** |
| No `0OIl`, mixed case, no `+/=` | **Base58** (crypto/BTC style) |
| `<~ ... ~>` wrapper | **Base85 / Ascii85** |
| `0-9a-f`, even length | **Hex** |
| `0`/`1` in groups of 8 | **Binary** |
| Space-separated `0-255` | **Decimal ASCII** |
| `\ooo` or leading-zero triples | **Octal** |
| `%41%42` | **URL / percent** |
| `&#65;` / `&amp;` | **HTML entities** |
| `.- / --- / .-.` | **Morse** |
| Unicode dots ⠋⠗ | **Braille** |

## Fast tools
- **CyberChef** (GUI) — *Magic* recipe auto-detects and chains. Best first move.
- CLI one-liners below when GUI isn't handy.

```bash
# Base64
echo -n "STRING" | base64 -d
echo -n "STRING" | base64 -d 2>/dev/null | xxd | head   # check if result is another blob

# Base32
echo -n "STRING" | base32 -d

# Hex -> ascii
echo -n "48656c6c6f" | xxd -r -p
python3 -c "print(bytes.fromhex('48656c6c6f').decode())"

# Binary -> ascii
echo "01001000 01101001" | python3 -c "import sys;print(''.join(chr(int(b,2)) for b in sys.stdin.read().split()))"

# Decimal -> ascii
python3 -c "print(''.join(chr(int(x)) for x in '72 105'.split()))"

# URL decode
python3 -c "import urllib.parse,sys;print(urllib.parse.unquote(sys.argv[1]))" "%48%69"

# HTML entities
python3 -c "import html,sys;print(html.unescape(sys.argv[1]))" "&#72;&#105;"

# ROT13 / ROT-any
echo "Uryyb" | tr 'A-Za-z' 'N-ZA-Mn-za-m'           # ROT13
python3 -c "import codecs;print(codecs.decode('Uryyb','rot13'))"

# Morse (with a small map) — or use CyberChef "From Morse Code"
```

## Base85 / Ascii85 / Base58 (Python)
```bash
python3 -c "import base64;print(base64.a85decode('BOu!rDZ'))"        # ascii85
python3 -c "import base64;print(base64.b85decode('STRING'))"          # base85
python3 - <<'PY'
import base58                      # pip: base58 ; or use CyberChef
print(base58.b58decode("StV1DL6CwTryKyV"))
PY
```

## Multi-layer chains ("decode until readable")
World-Class flags nest encodings. Loop until output is printable ASCII / a flag:

```bash
python3 - <<'PY'
import base64, re
s = open('s.txt','rb').read().strip()
for i in range(10):
    print(f"--- layer {i}: {s[:60]}")
    try:
        d = base64.b64decode(s, validate=True)
        if all(32 <= c < 127 or c in b'\n\r\t' for c in d):
            s = d; continue
    except Exception:
        pass
    break
print("RESULT:", s)
PY
```

- After each layer re-run triage: hex→b64→binary→text mixes are common.
- If a "decode" yields another opaque blob, keep going. If it yields letters that look
  shifted → hand off to `classical-ciphers.md`. If it yields file magic bytes → save it
  and go to `file-forensics.md`.

## Gotchas
- Strip whitespace/newlines before decoding (`tr -d ' \n'`).
- Base64 needs length %4 == 0; pad with `=` if truncated.
- Uppercase-only "base64" is usually **Base32**.
- A hex string may itself decode to Base64 — check the character set of each result.

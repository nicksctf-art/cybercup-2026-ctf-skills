---
name: ctf-image-stego
description: "CTF image analysis and steganography skill. Extracts hidden data from PNG/JPG/BMP/GIF: strings and appended archives, EXIF metadata, LSB steganography, steghide/outguess payloads, zsteg, colour-plane and bit-plane analysis, stereograms, QR/barcodes, and altered/wrong-size headers. Use when a flag ships as an image or the prompt says look closer / hidden / zoom / spectrum on a picture."
---

# Image analysis & steganography

Work outside-in: metadata → appended data → pixel-level → visual tricks.

## Always run this first pass
```bash
file img.*                       # real type vs extension
exiftool img.*                   # metadata: Comment, Artist, GPS, Software (flags hide here)
strings -n 6 img.* | grep -iE 'flag|ctf|cybercup|\{'
binwalk -e img.*                 # extract appended/embedded files (zips inside PNGs!)
xxd img.* | tail                 # data after IEND/EOI marker
```

## PNG-specific
```bash
zsteg -a img.png                 # LSB / channel / bit-plane stego (the #1 PNG tool)
pngcheck -vtp7 img.png           # broken chunks, wrong dimensions, hidden text chunks
```
- Wrong/incorrect IHDR dimensions can hide rows of pixels — fix width/height to reveal.

## JPG-specific
```bash
steghide info img.jpg            # is there a payload? (needs passphrase — try empty, common words, hints)
steghide extract -sf img.jpg -p ''      # extract; -p '' = no password
outguess -r img.jpg out.txt      # alternative JPG stego
stegseek img.jpg rockyou.txt     # brute steghide passphrase FAST
```

## Pixel / bit-plane analysis
- **StegSolve** (Java GUI): cycle colour planes, bit planes, XOR/AND/OR of channels — reveals LSB text/QRs.
- **Stegonline** (web) or `zsteg` cover the same ground on CLI.
```bash
# Quick LSB extract (python/PIL) — least significant bit of each channel
python3 - <<'PY'
from PIL import Image
px = Image.open('img.png').convert('RGB').getdata()
bits = ''.join(str(v & 1) for p in px for v in p)
by = bytes(int(bits[i:i+8],2) for i in range(0,len(bits)//8*8,8))
print(by[:200])
PY
```

## Visual tricks
- Adjust **brightness/contrast/levels** — faint text hidden in near-black/near-white.
- **Colour-channel isolation** — flag drawn in one channel only.
- **Zoom / crop** — tiny text in a corner; QR codes (`zbarimg img.png` to decode).
- **GIF frames**: `convert img.gif frame_%03d.png` then inspect each frame; flag split across frames.
- **Stereograms / difference of two near-identical images**: `compare a.png b.png diff.png`.

## Spectrogram note
If it's an image *of a waveform* or the prompt says "listen", it may really be audio →
`audio-signals.md`. Conversely a flag can be drawn into an audio spectrogram.

## Gotchas
- Try empty passphrase first for steghide; then words from the challenge title/prompt.
- `binwalk -e` output goes to `_img.extracted/` — check it.
- A "PNG" that `file` calls a Zip is just a renamed archive → `file-forensics.md`.
- Metadata GPS coordinates often chain into an `osint.md` step.

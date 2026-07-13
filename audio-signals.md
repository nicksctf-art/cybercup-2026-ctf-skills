---
name: ctf-audio-signals
description: "CTF audio and signal analysis skill. Recovers flags from WAV/MP3/OGG/FLAC: metadata tags, spectrogram-hidden text, Morse/DTMF tones, SSTV images, LSB audio stego, reversed/slowed audio, stereo-channel and phase tricks, and modem/data-over-sound. Use when a flag ships as an audio file or the prompt says listen, tone, frequency, spectrogram, Morse, or SSTV."
---

# Audio & signal analysis

Inspect metadata → view the spectrogram → decode tones → bit-level stego.

## First pass
```bash
file audio.*
exiftool audio.*                     # ID3/Vorbis comments, artist/title (flags hide here)
mediainfo audio.*                    # channels, sample rate, duration, hidden tracks
strings -n 6 audio.* | grep -iE 'flag|ctf|\{'
binwalk audio.*                      # appended files
```

## Spectrogram — the #1 audio-CTF technique
Flags are frequently *drawn* into the frequency spectrum.
- **Audacity** (GUI): open → track dropdown → **Spectrogram** view. Zoom to read text.
- **Sonic Visualiser**: add a spectrogram layer; better for faint text.
- CLI render:
```bash
sox audio.wav -n spectrogram -o spec.png       # then view spec.png
# or ffmpeg:
ffmpeg -i audio.wav -lavfi showspectrumpic=s=1600x900 spec.png
```

## Tones
- **Morse:** distinct short/long beeps → decode by ear or with `morse2ascii` / online tone decoders.
- **DTMF** (phone keypad tones): `multimon-ng -a DTMF -t wav audio.wav` → digits.
- **Multi-tone / modem:** try `minimodem --rx 1200 < audio.wav` for FSK data-over-sound.

## SSTV (slow-scan TV — audio that encodes a picture)
- Warbling/repeating tones → decode with **QSSTV** or `sstv` python tool → image → `image-stego.md`.

## Playback manipulation (Audacity)
- **Reverse** the track — backwards speech/flag.
- **Change speed/tempo** — slowed-down tones become audible Morse.
- **Split stereo → mono**: left vs right channel can carry different data; or subtract channels
  (invert one, mix) to cancel music and expose a hidden layer.
- **Phase / pan** tricks: pan-hidden content.

## Bit-level / LSB audio stego
```bash
# WAV LSB extraction (16-bit PCM samples)
python3 - <<'PY'
import wave
w=wave.open('audio.wav','rb'); f=w.readframes(w.getnframes())
bits=''.join(str(b & 1) for b in f)
by=bytes(int(bits[i:i+8],2) for i in range(0,len(bits)//8*8,8))
print(by[:200])
PY
```
- Try **DeepSound** / **Sonic-Visualiser** for tool-specific stego if hinted.

## Gotchas
- If MP3, the flag is often in ID3 comment/lyrics — check `exiftool` before deep analysis.
- Spectrogram text may be near the top of the frequency range — zoom the Y axis.
- Convert to WAV first for tools that dislike compressed input: `ffmpeg -i in.mp3 out.wav`.
- Very high/low frequencies may be inaudible but visible on the spectrogram.

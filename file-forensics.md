---
name: ctf-file-forensics
description: "CTF file forensics skill. Identifies and repairs unknown/corrupt files via magic bytes, carves embedded files (binwalk/foremost), cracks and inspects archives (zip/rar/7z/gz), analyses network captures (pcap) with Wireshark/tshark, recovers data from disk/memory images, and reverses simple binaries. Use when a flag ships as an unknown, corrupt, or container file, a packet capture, or a disk/memory dump."
---

# File forensics

Identify the true type, carve out what's hidden, then dig into the specific container.

## Identify & carve (always)
```bash
file mystery                     # true type (extension lies)
xxd mystery | head               # magic bytes — compare to table below
strings -n 6 mystery | grep -iE 'flag|ctf|cybercup|\{'
binwalk mystery                  # spot embedded files
binwalk -e mystery               # extract them (-> _mystery.extracted/)
foremost -i mystery -o carved/   # alternative carver
```

### Magic-byte quick table (fix wrong/missing headers)
| Hex (start) | Type |
|-------------|------|
| `FF D8 FF` | JPG |
| `89 50 4E 47` | PNG |
| `47 49 46 38` | GIF |
| `25 50 44 46` | PDF |
| `50 4B 03 04` | ZIP / DOCX / JAR / APK |
| `52 61 72 21` | RAR |
| `37 7A BC AF` | 7z |
| `1F 8B` | GZIP |
| `42 4D` | BMP |
| `49 44 33` / `FF FB` | MP3 |
| `52 49 46 46` | WAV/AVI (RIFF) |
| `7F 45 4C 46` | ELF binary |
- **Corrupt header:** if `file` says "data" but you expect a PNG, fix the first bytes:
  `printf '\x89PNG\r\n\x1a\n' | dd of=img.png bs=1 count=8 conv=notrunc`.

## Archives
```bash
unzip -l a.zip                   # list without extracting
unzip a.zip                      # extract
7z x a.7z ; unrar x a.rar
# Password-protected:
zip2john a.zip > h ; john --wordlist=rockyou.txt h
fcrackzip -u -D -p rockyou.txt a.zip
rar2john a.rar > h ; john h
```
- **Nested archives** ("matryoshka"): script a loop to keep extracting until you hit non-archive.
- **Zip tricks:** hidden comment (`unzip -z`), concatenated data, fake CRC.

## Packet captures (.pcap / .pcapng)
```bash
capinfos cap.pcap                # overview
tshark -r cap.pcap -q -z io,phs  # protocol hierarchy — what's in it?
tshark -r cap.pcap -Y 'http' -T fields -e http.request.full_uri
strings cap.pcap | grep -iE 'flag|ctf|\{'
```
- **Wireshark GUI:** *Follow TCP/HTTP Stream* to reassemble conversations.
- **Export objects:** File → Export Objects → HTTP/SMB (recovers transferred files).
- **Credentials/creds in cleartext**, DNS-exfil (long subdomains), ICMP-data exfil.
- **USB keystrokes:** HID capture → map usage codes to keys (well-known CTF script).

## Disk / memory images
```bash
# Disk
mmls disk.img ; fls -r -o <offset> disk.img ; icat -o <offset> disk.img <inode> > out
testdisk / photorec disk.img     # recover deleted files
# Memory (Volatility 3)
vol -f mem.raw windows.pslist
vol -f mem.raw windows.cmdline
vol -f mem.raw windows.filescan | grep -i flag
```

## Simple binaries
```bash
./bin ; strings bin | less
ltrace ./bin ; strace ./bin
# Static: Ghidra / radare2 (r2 -A bin; then 'iz', 'pdf @ main')
# Flag often gated behind a strcmp — read the compared string in the disassembly.
```

## Gotchas
- Check for data **appended after** the logical EOF (`binwalk`, `xxd | tail`).
- `binwalk -e` sometimes needs `sudo`/`--run-as=root`; check the extracted subdir.
- Recovered files loop back into other playbooks (image/audio/doc) — re-triage each.

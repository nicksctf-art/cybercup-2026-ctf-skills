---
name: ctf-document-inspection
description: "CTF document inspection skill. Pulls hidden data from PDFs and Office files (DOCX/XLSX/PPTX): metadata, hidden/white text, layers and annotations, embedded objects and attachments, JavaScript, revision history, redaction failures, and the underlying XML/zip structure. Use when a flag ships as a PDF or Office document, or the prompt mentions metadata, hidden text, comments, tracked changes, or redaction."
---

# Document inspection

Office files are ZIP archives; PDFs are structured text+objects. Both hide data in
metadata, hidden layers, and embedded streams.

## Universal first pass
```bash
file doc.*
exiftool doc.*                       # author, title, custom fields, "Keywords" often = flag
strings -n 6 doc.* | grep -iE 'flag|ctf|cybercup|\{'
binwalk doc.*                        # embedded files
```

## PDF
```bash
pdfinfo doc.pdf                      # metadata
pdftotext doc.pdf - | less           # all text incl. white/tiny/off-page text
pdf-parser.py doc.pdf                # objects, streams, JavaScript
pdfdetach -list doc.pdf              # attachments; -saveall to extract
peepdf doc.pdf                       # interactive: JS, suspicious objects
mutool show doc.pdf x                # low-level object inspection
```
- **Redaction fail:** select-all + copy, or `pdftotext`, often reveals "blacked-out" text
  that was only visually covered.
- **Hidden layers/OCGs:** open in a viewer and toggle layers.
- **Images inside:** `pdfimages -all doc.pdf img` → then `image-stego.md`.

## DOCX / XLSX / PPTX (they're ZIPs)
```bash
unzip -o doc.docx -d doc_x && ls -R doc_x
# Key files:
#   word/document.xml        main text (grep for flag)
#   docProps/core.xml        author/title metadata
#   docProps/app.xml         company/template
#   word/comments.xml        review comments
#   word/media/              embedded images -> image-stego.md
grep -rniE 'flag|ctf|cybercup|\{' doc_x/
```
- **Hidden/white text:** search `document.xml` directly — colour/size don't matter in XML.
- **Tracked changes / revisions:** deleted text lives in `<w:del>` tags.
- **Excel:** flag split across cells, hidden sheets/rows/columns, or in defined names/formulas.
  `unzip` then read `xl/sharedStrings.xml` and `xl/worksheets/*.xml`.
- **Macros (VBA):** `olevba doc.docm` (oletools) dumps macro source — flags/payloads there.

## Legacy OLE (.doc/.xls/.ppt)
```bash
oleid doc.doc            # oletools: flags, macros, objects
oledump.py doc.doc       # enumerate streams; -s N -d dump a stream
```

## Gotchas
- The visible page is a lie — always read the raw XML / `pdftotext` output.
- Check `docProps/custom.xml` for custom metadata properties.
- Fonts/objects can carry appended data past the file's logical end (`binwalk`).
- Embedded media almost always chains into stego → keep `image-stego.md`/`audio-signals.md` open.

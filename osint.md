---
name: ctf-osint
description: "CTF open-source intelligence skill. Solves 'who/where/when' flags from public sources: reverse image search and image geolocation, EXIF GPS, username/handle pivoting across platforms, people and company lookups, historical web archives, map/street-view landmark identification, and metadata-to-source tracing. Use when a flag is a person, handle, photo, location, event, or organisation to identify using only public information."
---

# OSINT — open-source intelligence

CTF OSINT rewards **literal, thorough searching** and pivoting between clues. Everything
needed is public. Preserve findings (screenshots, URLs) as you go.

## Start from what you're given
- **A phrase/quote:** search it verbatim in quotes. Unusual strings are unique.
- **A username/handle:** pivot across platforms.
- **A photo:** reverse image search + geolocation.
- **A name/company:** public records, social, domain records.

## Reverse image search & geolocation
- Run the image through **Google Lens**, **Yandex** (best for faces/places), **Bing Visual**, **TinEye**.
- Pull EXIF first — GPS may already be there:
```bash
exiftool photo.jpg | grep -iE 'gps|location|date|make|model'
```
- **Geolocate by content** (GeoGuessr method): road-line colour, license plates, language on
  signs, architecture, vegetation, sun position, bollard/pole style, driving side.
- Cross-check landmarks in **Google Maps / Street View / Earth**; verify with a second angle.

## Username / handle pivoting
```bash
sherlock TARGET_HANDLE          # search 100s of sites for the username
maigret TARGET_HANDLE           # richer, extracts profile data
holehe email@example.com        # which sites an email is registered on
```
- Reuse of a handle across platforms leaks real name, location, other accounts.

## People / company / domain
```bash
whois example.com               # registrant, dates, nameservers
# Subdomains / infra (only against challenge-provided targets):
# crt.sh (cert transparency), Shodan/Censys for exposed services.
```
- **theHarvester** for emails/hosts tied to a domain: `theHarvester -d example.com -b all`.
- LinkedIn/company pages for employee names → email format → next clue.

## Time travel & archives
- **Wayback Machine** (`web.archive.org`) — deleted pages, old content, robots history.
- **archive.today** — snapshots the Wayback missed.
- Google **cache** and site-specific search: `site:example.com "keyword"`.
- Google **dorking**: `intitle:`, `inurl:`, `filetype:pdf`, `"exact phrase"`.

## Social / event tracing
- Match timestamps + location across posts to pin down when/where.
- Flight/ship/train trackers, weather archives, and sun-position calculators to confirm time.
- Public Git history: `github.com` search, commit metadata (author email!), leaked secrets.

## Workflow
1. Extract every literal clue (names, numbers, EXIF, background details).
2. Pick the most unique clue and search it verbatim.
3. Pivot: each answer usually reveals the next clue (chain).
4. **Verify** with a second independent source before submitting.
5. Screenshot + save URLs — you may need to justify or re-find the flag.

## Gotchas & ethics
- Stay strictly within the challenge scope — public info about the intended target only;
  no harassment, no accessing private/non-authorized accounts or systems.
- Yandex beats Google for non-US places and faces.
- Don't over-think Academy-tier: the answer is often the first honest search result.

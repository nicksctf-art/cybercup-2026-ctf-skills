# Security Policy

## Scope and intended use
This repository holds methodology notes for **authorized CTF competition play only**.
Nothing here targets third-party systems.

## Reporting a problem
If you find a bug in the scrubber (`scrub.py`) that lets a flag, key or token through,
or any other security issue, please open a private security advisory via the repo's
**Security → Report a vulnerability** tab, or open an issue without including the
sensitive value.

## Design guarantees
- `scrub.py` blocks flags (`word{...}`), private keys and common API tokens before commit.
- It fails closed: outside a git repo it refuses to vouch for anything.
- It is covered by `tests/test_scrub.py`, and CI runs the suite on every push.

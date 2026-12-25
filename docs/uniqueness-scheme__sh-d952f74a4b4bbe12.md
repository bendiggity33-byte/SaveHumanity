# Unique file identification (Windows-safe, hash-based)

Requirement: rename all project files so the same name in a parallel project nearly cannot collide — "like a bitcoin hash" — while remaining downloadable/accessible on Windows.

## Scheme (`sh8c4f2a9e1b7d6c/uid.py`)
- **Project salt:** `sh8c4f2a9e1b7d6c/SaveHumanity/dc1ff319/` (branch base). A parallel project with a different salt produces different IDs for identical filenames.
- **SH-UID:** `SHA-256(salt + repo_relative_path)[:16]` (64-bit prefix; collision across projects requires a SHA-256 prefix collision).
- **Canonical filename:** `<slug>__sh-<SH-UID>.<ext>` — only `[a-z0-9_.-]`, ≤120 chars, never a Windows reserved device name (CON/PRN/AUX/NUL/COM1–9/LPT1–9), no trailing dot/space → downloads and opens cleanly on Windows (validated by `is_windows_safe` + unit test).
- **Python modules** live inside the hash-named package directory `sh8c4f2a9e1b7d6c/` so their full path is itself unique and importable; each file header records its derivation.
- **Mandated exceptions** (platform-required paths, identity carried in manifest): `README.md`, `.github/workflows/` directory structure, `__init__.py`, generated hosting aliases `dashboard/index.html`/`bets.html` (GitHub Pages requirement; canonical suffixed files also written).
- **Content hash utility:** `rename_to_content_hash(path)` renames any file to `<stem>__sh-<SHA-256(content)[:16]><ext>` (dry-run by default) for content-addressed artifacts.
- **Registry:** `manifest__sh-59c41c167c0283d3.json` maps every repo file → SH-UID → GitHub URL. Regenerate: `python -m sh8c4f2a9e1b7d6c.cli manifest`.

Example: `data/sample_slate.json` → `data/sample_slate__sh-1a84ae9b292b1d13.json`.

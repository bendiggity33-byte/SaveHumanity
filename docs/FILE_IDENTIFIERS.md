# file-uid: b51f635fbb577540 (over content excluding this line; see FILE_IDENTIFIERS.json)
# File identifiers — unique, Windows-safe names

## Problem
Parallel agents/projects working on the same system generate files with
colliding names (`report.md`, `dashboard.html`, …) in different repos, and
mis-named downloads overwrite each other.

## Scheme (implemented in `tools/file_uids.py`)
Every file gets a **content UID**: the first 16 hex characters of the
SHA-256 of its bytes (with any `# file-uid:` stamp line excluded from the
hash, so stamping never changes a file's own UID).

- **Generated artifacts** (reports, site-state snapshots, injury PDFs,
  pre-registrations, fixtures) are *named* `stem.<uid16>.ext`, e.g.
  `reports/TRADE_ANALYSIS_AND_STRATEGY_RESEARCH.11b069dcefb1c920.md`.
  Two projects share such a filename only if the contents are identical.
- **Source files** keep importable/deployable names (Python imports and
  GitHub Pages URLs depend on them), but each carries its UID in the
  `FILE_IDENTIFIERS.json` manifest at the repo root **and** (for
  `.py/.md/.yml/.html`) in a `# file-uid:` header line.
- **Windows safety:** hex-only UIDs contain no `<>:"/\|?*`, no trailing
  dots/spaces, and no reserved device names (CON, PRN, AUX, NUL, COM1…);
  stems never begin with a dot. All names download cleanly on Windows.

## Commands
```
python tools/file_uids.py manifest     # (re)build FILE_IDENTIFIERS.json
python tools/file_uids.py stamp        # stamp headers + rebuild manifest
python tools/file_uids.py verify       # manifest matches current contents?
python tools/file_uids.py artifact reports/NAME.md   # print UID-renamed path for a copy
```

## Trade-off (flagged)
Renaming *source* files with UID suffixes would break Python module
imports and Pages URLs. The manifest + header stamp gives the same
collision resistance for identification/verification without breaking
execution; generated/downloadable artifacts get the full UID-in-filename
treatment. See Limitations L16-adjacent note in the master links doc.

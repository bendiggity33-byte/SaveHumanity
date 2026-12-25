"""Windows-safe hashed file naming (SH2 scheme).

Scheme:  <slug>_sh2<16 hex chars of sha256(NAMESPACE::slug)>.<ext>
- 16 hex chars = 64 bits: collision chance among any realistic file count is
  negligible, and the slug is human-readable, so a file stays identifiable.
- Only [a-z0-9_.] is emitted: no <>:"/\\|?*, no trailing dot/space, no reserved
  Windows device names (CON, PRN, AUX, NUL, COM1..9, LPT1..9), so every file
  downloads and opens cleanly on Windows (and Linux/macOS).
- Platform-mandated names are exempt and must stay canonical or GitHub breaks:
  .github/workflows/*.yml, docs/index.html (Pages), README.md, .gitignore.
"""
import hashlib
import re

NAMESPACE = "SaveHumanity::SH2::v1"
RESERVED = {"con", "prn", "aux", "nul"} | {f"com{i}" for i in range(1, 10)} | {f"lpt{i}" for i in range(1, 10)}
_UNSAFE = re.compile(r"[^a-z0-9_]+")


def slugify(text: str) -> str:
    s = _UNSAFE.sub("_", text.lower()).strip("_") or "artifact"
    if s in RESERVED or s.split(".")[0] in RESERVED:
        s = f"sh2_{s}"
    return s


def hash16(slug: str) -> str:
    return hashlib.sha256(f"{NAMESPACE}::{slug}".encode("utf-8")).hexdigest()[:16]


def unique_name(slug: str, ext: str) -> str:
    """Canonical SH2 file name for a logical artifact."""
    s = slugify(slug)
    e = slugify(ext.lstrip("."))
    return f"{s}_sh2{hash16(s)[:16]}.{e}" if e else f"{s}_sh2{hash16(s)[:16]}"


def artifact_name(slug: str, ext: str, content: bytes = b"", when: str = "") -> str:
    """Runtime artifact name: slug + date + short content hash (zip-safe)."""
    s = slugify(slug)
    ch = hashlib.sha256(content).hexdigest()[:12] if content else hash16(s)
    date = slugify(when) if when else ""
    stem = f"{s}_{date}_sh2{s[:0]}{ch}" if date else f"{s}_sh2{ch}"
    return f"{stem}.{slugify(ext.lstrip('.'))}"


def is_windows_safe(name: str) -> bool:
    if any(c in name for c in '<>:"/\\|?*'):
        return False
    if name != name.strip() or name.endswith(".") or name.endswith(" "):
        return False
    stem = name.split(".")[0].lower()
    if stem in RESERVED:
        return False
    if len(name) > 240:  # stay well under the 255-char Windows component limit
        return False
    return True


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

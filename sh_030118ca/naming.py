"""sh_030118ca naming module — session-unique, Windows-safe file names.

Every project file carries a deterministic ``<slug>__<sha256_16>.<ext>`` suffix
(ASCII-only, no spaces, no reserved characters -> valid on Windows MAX_PATH < 260).
The 16-hex-char SHA-256 suffix (64 bits of entropy) makes accidental collision
with parallel projects or other repo files effectively impossible.
"""
import hashlib
import re
from pathlib import Path

SESSION = "arena-030118ca-savehumanity"

_WINDOWS_RESERVED = re.compile(r'[<>:"/\\|?*\x00-\x1f ]')
_SAFE_SLUG = re.compile(r"[^a-z0-9_\-]+")


def slugify(text):
    """Sanitize an arbitrary string into a Windows-safe slug fragment."""
    text = text.strip().lower()
    text = _WINDOWS_RESERVED.sub("_", text)
    text = _SAFE_SLUG.sub("_", text)
    text = re.sub(r"_+", "_", text).strip("_")
    if not text:
        text = "unnamed"
    if len(text) > 64:
        text = text[:64].strip("_")
    return text


def short_hash(text, length=16):
    """Deterministic hex short hash of `text` (default 16 hex chars = 64 bits)."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:length]


def unique_name(slug, ext, hash_length=16, key_material=None):
    """Return a Windows-safe filename ``<slug>__<hash16>.<ext>``.

    The hash is derived from the slug itself (plus optional extra key material),
    so the same logical file always maps to the same name (stable content-addressing)
    while parallel sessions writing the same slug get distinct names when they pass
    their own session key material.
    """
    slug = slugify(slug)
    ext = ext.lstrip(".").lower()
    if not re.fullmatch(r"[a-z0-9]{1,10}", ext):
        ext = "dat"
    key = f"{SESSION}|{slug}|{ext}|{key_material or ''}"
    return f"{slug}__{short_hash(key, hash_length)}.{ext}"


def unique_path(directory, slug, ext, hash_length=16):
    """Return ``<directory>/<slug>__<hash16>.<ext>`` as a Path."""
    return Path(directory) / unique_name(slug, ext, hash_length)


def file_sha256(path):
    """Stream-hash a file with SHA-256 (hex digest)."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def ledger_prev_hash(prev, record_dict):
    """Compute the chain hash for the tamper-evident trade ledger."""
    import json
    return short_hash(f"{prev or 'GENESIS'}|{json.dumps(record_dict, sort_keys=True, default=str)}", 32)


if __name__ == "__main__":
    import sys
    for s in sys.argv[1:]:
        print(unique_name(s, "md"))

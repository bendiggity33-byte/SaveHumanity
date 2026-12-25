"""sh_14e309be — official-source verification pack (arena coordinates + ESPN endpoints).

Session: arena-14e309be-savehumanity (claim issue #58, branch
arena/14e309be-savehumanity). Non-overlapping scope: everything under
sh_14e309be/, workflows named sh-14e309be-*__<hash>.yml, and the root doc
SUPREME_MASTER_RESEARCH_LINKS_14e309be.md.

Every module file carries a deterministic Windows-safe SHA-256 short-hash
suffix <slug>__<sha256_12>.py; this __init__ provides a hash-name module
loader so import slugs stay stable regardless of hashed filenames.

Importing this package never performs network I/O; network access lives
inside collector functions only.
"""
import importlib.util
import pathlib
import re
import sys

__version__ = "1.0.0"
SESSION_ID = "arena-14e309be-savehumanity"
SALT = SESSION_ID

_HASH_FILE_RE = re.compile(
    r"^(?P<slug>[A-Za-z0-9][A-Za-z0-9_-]*?)__(?P<hash>[0-9a-f]{12})\.py$")

_ORDER = ["uids", "arena_table", "espn_registry", "collector",
          "reportgen", "cli"]

_pkg_dir = pathlib.Path(__file__).resolve().parent


def _load_hashed(slug: str):
    """Import a module by its import slug, discovering its hashed filename."""
    for cand in sorted(_pkg_dir.glob(f"{slug.replace('_', '-')}__*.py")) or \
            sorted(_pkg_dir.glob(f"{slug}__*.py")):
        m = _HASH_FILE_RE.match(cand.name)
        if m and m.group("slug").replace("-", "_") == slug:
            spec = importlib.util.spec_from_file_location(
                f"{__name__}.{slug}", str(cand))
            mod = importlib.util.module_from_spec(spec)
            sys.modules[spec.name] = mod
            spec.loader.exec_module(mod)
            return mod
    raise ImportError(f"no hashed module found for slug {slug!r}")


def __getattr__(name: str):
    if name.startswith("_"):
        raise AttributeError(name)
    slug = name.lower()
    if slug in _ORDER:
        return _load_hashed(slug)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = list(_ORDER)

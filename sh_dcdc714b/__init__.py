"""sh_dcdc714b — persistent WebSocket tracker pack (Kalshi demo, 24/7 design).

Session: arena-dcdc714b-savehumanity (claim issue #83, task #39, branch
arena/dcdc714b-savehumanity). Non-overlapping scope: everything under
sh_dcdc714b/, workflows named sh-dcdc714b-*__<hash>.yml, and the root doc
SUPREME_MASTER_RESEARCH_LINKS_dcdc714b.md. The integration agent's files
(savehumanity/tracking.py, live-tracker.yml) are NOT touched; wiring in is
requested via the coordination board.

Every module file carries a deterministic Windows-safe SHA-256 short-hash
suffix <slug>__<sha256_12>.py; this __init__ provides a hash-name module
loader so import slugs stay stable regardless of hashed filenames.

Importing this package never performs network I/O; network access lives
inside ws_client/daemon functions only.
"""
import importlib.util
import pathlib
import re
import sys

__version__ = "1.0.0"
SESSION_ID = "arena-dcdc714b-savehumanity"
SALT = SESSION_ID

_HASH_FILE_RE = re.compile(
    r"^(?P<slug>[A-Za-z0-9][A-Za-z0-9_-]*?)__(?P<hash>[0-9a-f]{12})\.py$")

_ORDER = ["uids", "ws_client", "state_store", "mock_ws_server", "daemon",
          "evaluate_persistence", "cli"]

_pkg_dir = pathlib.Path(__file__).resolve().parent


def _load_hashed(slug: str):
    """Import a module by its import slug, discovering its hashed filename."""
    for cand in sorted(_pkg_dir.glob(f"{slug}__*.py")):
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

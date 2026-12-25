"""sh_c3c1f71f — isolated end-to-end Kalshi-demo research & trading pack.

Session: arena-c3c1f71f-savehumanity (GitHub issue #35, branch arena/c3c1f71f-savehumanity).

Every module file in this package carries a deterministic, Windows-safe
SHA-256 short-hash suffix:  <slug>__<sha256_12>.py
This __init__ implements a two-pass loader so modules keep stable import
slugs (`from sh_c3c1f71f import gates`) regardless of their hashed filenames.

Platform-mandated filename exceptions (documented in research/limitations):
  __init__.py, __main__.py, tests/conftest.py, .gitignore — tools require
  these exact names; every other file in this scope is hash-suffixed.

Importing this package must never perform network I/O; all network access
lives inside functions of kalshi_api/kalshi_ws/sportsdata.
"""
import importlib.util
import pathlib
import re
import sys

__version__ = "1.0.0"
SESSION_ID = "arena-c3c1f71f-savehumanity"
SALT = SESSION_ID

_HASH_FILE_RE = re.compile(r"^(?P<slug>[A-Za-z0-9][A-Za-z0-9_-]*?)__(?P<hash>[0-9a-f]{12})\.py$")

# Dependency-safe execution order (layers: naming -> models -> infra -> engines
# -> analytics -> reporting -> orchestration).
_ORDER = [
    "uids", "model_core", "audit",
    "kalshi_api", "kalshi_ws", "mock_market", "sportsdata", "injuries",
    "estimators", "simulation", "gates", "sizing", "strategy", "ledger",
    "portfolio", "tracker", "timeprice", "weather", "parlays", "backtest",
    "selfimprove", "reports", "dashboard_data", "pipeline", "cli",
]


def discover_modules(pkg_dir=None):
    """Return {slug: path} for every hash-suffixed module in the package."""
    d = pathlib.Path(pkg_dir if pkg_dir is not None else pathlib.Path(__file__).resolve().parent)
    out = {}
    for f in sorted(d.glob("*.py")):
        if f.name.startswith("__"):
            continue
        m = _HASH_FILE_RE.match(f.name)
        if m:
            out[m.group("slug")] = f
    return out


def _register_and_load():
    found = discover_modules()
    staged = {}
    for slug, path in found.items():
        full = f"{__name__}.{slug}"
        if full in sys.modules:
            staged[slug] = sys.modules[full]
            continue
        spec = importlib.util.spec_from_file_location(full, path)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[full] = mod
        setattr(sys.modules[__name__], slug, mod)
        staged[slug] = (mod, spec)
    for slug in list(_ORDER) + sorted(set(found) - set(_ORDER)):
        entry = staged.get(slug)
        if entry is None or isinstance(entry, tuple) is False:
            continue
        mod, spec = entry
        try:
            spec.loader.exec_module(mod)
        except Exception:
            # Leave a loud marker instead of hiding a broken module.
            setattr(mod, "_LOAD_ERROR_", sys.exc_info())
            raise


_register_and_load()

"""conftest — platform-mandated exact filename (documented exception to the
hash-naming rule). Puts the repo root on sys.path and seeds fixtures once."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from sh_c3c1f71f import sportsdata  # noqa: E402

if sportsdata.load_fixture("teams") is None:
    sportsdata.seed_fixtures()

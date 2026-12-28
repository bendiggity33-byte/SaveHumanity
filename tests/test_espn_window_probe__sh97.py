"""Offline guarantees for the sh97 ESPN window probe (no network)."""
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "espn_window_probe_sh97", ROOT / "scripts" / "espn_window_probe__sh97.py")
probe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(probe)


def test_every_variant_url_is_espn_scoreboard_only():
    for base in probe.LEAGUES.values():
        for _, q in probe.VARIANTS:
            url = base + (f"?{q}" if q else "")
            probe._assert_allowed(url)  # must not raise


@pytest.mark.parametrize("bad", [
    "https://api.elections.kalshi.com/trade-api/v2/portfolio/orders",
    "https://demo-api.kalshi.co/trade-api/v2/markets",
    "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/injuries",
    "http://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard",
])
def test_refuses_non_allowlisted_targets(bad):
    with pytest.raises(ValueError):
        probe._assert_allowed(bad)


def test_probe_source_has_no_credentials_or_order_paths():
    text = (ROOT / "scripts" / "espn_window_probe__sh97.py").read_text()
    for forbidden in ("KALSHI_", "PRIVATE_KEY", "/portfolio", "/orders", "POST", "requests."):
        assert forbidden not in text, forbidden

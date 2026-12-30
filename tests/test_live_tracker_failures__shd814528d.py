"""Regression tests for the live-tracker failures of 2026-12-30.

Three confirmed defects, each with a test that fails on the pre-fix code:

1. **Null PnL crash** — ``record.get("pnl", {}).get("settled")`` raises
   ``AttributeError`` when ``pnl`` is present but ``None`` (a settled flag was
   assumed to imply a mapping). The live tracker died with
   ``'NoneType' object has no attribute 'get'`` inside ``live_opportunities``.
   The default in ``dict.get`` only covers a MISSING key, never a null value.

2. **Empty ticker input** — an empty/missing ``TRACKED_TICKERS`` must not
   produce API requests with an empty ticker, and must not report success as
   if it had polled something.

3. **Unsafe pipe masking** — ``python3 -m ... | tail`` hides a non-zero exit
   code from GitHub Actions. Workflows must use ``set -o pipefail`` (or stop
   piping) so a crash is a red build, not a green one.

These tests import both the canonical package (``savehumanity``) and the
live-tracker package (``savehumanity_534a81c9``) because both shipped the
same defect class.
"""
from __future__ import annotations

import inspect
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


# ---------------------------------------------------------------------------
# 1. Null PnL
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("module_name", ["savehumanity.analysis",
                                         "savehumanity_534a81c9.analysis"])
def test_is_settled_record_handles_every_pnl_shape(module_name):
    mod = __import__(module_name, fromlist=["is_settled_record"])
    assert mod.is_settled_record({"pnl": {"settled": True}}) is True
    assert mod.is_settled_record({"pnl": {"settled": False}}) is False
    assert mod.is_settled_record({"pnl": None}) is False          # the crash
    assert mod.is_settled_record({"pnl": {}}) is False
    assert mod.is_settled_record({}) is False
    assert mod.is_settled_record({"pnl": "settled"}) is False      # wrong type
    assert mod.is_settled_record(None) is False


def test_analyse_trades_tolerates_null_pnl_records():
    """A single unsettled (null-pnl) row must not break the whole analysis."""
    from savehumanity.analysis import analyse_trades

    records = [
        {"strategy_id": "S1", "pnl": None, "decision": "TRADE"},
        {"strategy_id": "S1", "pnl": {}, "decision": "REJECT"},
        {"strategy_id": "S1", "decision": "TRADE"},
        {"strategy_id": "S2", "pnl": {"settled": True, "pnl_dollars": 1.0},
         "contracts": 1, "price_dollars": 0.5, "decision": "TRADE",
         "event_label": "real", "ticker": "KXNBAGAME-26DEC26-X"},
    ]
    out = analyse_trades(records)
    assert isinstance(out, dict) and out  # no exception, real row still counted


def test_no_unsafe_pnl_dict_chaining_anywhere():
    """Defect-class guard: ``.get("pnl", {}).get(...)`` must not come back.

    AST-based so that documentation quoting the anti-pattern is not flagged:
    only real call chains count.
    """
    import ast

    def is_unsafe(node: ast.AST) -> bool:
        return (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "get"
            and isinstance(node.func.value, ast.Call)
            and isinstance(node.func.value.func, ast.Attribute)
            and node.func.value.func.attr == "get"
            and node.func.value.args
            and isinstance(node.func.value.args[0], ast.Constant)
            and node.func.value.args[0].value == "pnl"
            and len(node.func.value.args) >= 2
            and isinstance(node.func.value.args[1], ast.Dict)
        )

    offenders = []
    paths = list(ROOT.glob("savehumanity/**/*.py")) + list(ROOT.glob("savehumanity_*/**/*.py"))
    for path in paths:
        try:
            tree = ast.parse(path.read_text(encoding="utf-8", errors="ignore"))
        except SyntaxError:  # pragma: no cover - a syntax error is its own failure
            continue
        for node in ast.walk(tree):
            if is_unsafe(node):
                offenders.append(f"{path.relative_to(ROOT)}:{node.lineno}")
    assert offenders == [], (
        "null-unsafe pnl access reintroduced (use analysis.is_settled_record):\n"
        + "\n".join(offenders))


def test_live_opportunities_uses_the_settled_predicate():
    """The exact function that crashed must consult the guarded helper."""
    from savehumanity_534a81c9 import pipeline

    src = inspect.getsource(pipeline.live_opportunities)
    assert "is_settled_record" in src
    assert '.get("pnl", {})' not in src


# ---------------------------------------------------------------------------
# 2. Empty ticker inputs
# ---------------------------------------------------------------------------
class _RecordingClient:
    """Stub Kalshi client that records every request parameter set."""

    def __init__(self, markets=None):
        self.calls: list[dict] = []
        self._markets = markets or {}

    def get_markets(self, **kwargs):
        self.calls.append(dict(kwargs))
        assert kwargs.get("series_ticker"), "series_ticker must never be empty"
        return {"markets": self._markets.get(kwargs.get("series_ticker"), [])}

    def get_market(self, ticker, *a, **kw):
        self.calls.append({"ticker": ticker})
        assert ticker, "ticker must never be empty"
        raise AssertionError("discovery must not poll individual markets")


def test_discover_tickers_returns_empty_without_invalid_requests():
    from savehumanity_534a81c9.pipeline import discover_tickers

    class _Ledger:
        def __init__(self):
            self.entries = []

        def append(self, kind, payload):
            self.entries.append((kind, payload))

    client = _RecordingClient()
    ledger = _Ledger()
    assert discover_tickers(client, ledger, cap=5) == []
    # Every request carried a real series ticker; no empty-ticker calls.
    assert client.calls and all(c.get("series_ticker") for c in client.calls)
    # And nothing claimed success: no FINDING entry was written.
    assert [e for e in ledger.entries if e[0] == "FINDING"] == []


def test_discover_tickers_skips_markets_without_ticker_or_mid():
    from savehumanity_534a81c9.pipeline import discover_tickers

    class _Ledger:
        def __init__(self):
            self.entries = []

        def append(self, kind, payload):
            self.entries.append((kind, payload))

    client = _RecordingClient(markets={"KXNBAGAME": [
        {"ticker": "", "volume_fp": "10", "yes_bid_dollars": "0.5"},      # no ticker
        {"ticker": "KXNBAGAME-1", "volume_fp": "10", "yes_bid_dollars": "0"},  # degenerate quote
        {"ticker": "KXNBAGAME-2", "volume_fp": "9", "yes_bid_dollars": "0.42"},
    ]})
    out = discover_tickers(client, _Ledger(), cap=10)
    assert out == ["KXNBAGAME-2"]


def test_workflow_ticker_env_is_never_a_bare_flag():
    """``--tickers ${{ vars.X }}`` with an empty var must not leave a dangling
    flag next to another option; the workflow passes tickers via env instead."""
    for wf in (ROOT / ".github" / "workflows").glob("*.yml"):
        text = wf.read_text(encoding="utf-8")
        bad = re.findall(r"--tickers\s+\$\{\{\s*vars\.[A-Z_]+\s*\}\}", text)
        assert bad == [], (
            f"{wf.name} interpolates an unset-able repo variable directly on the "
            "command line (empty value = dangling flag); use an env variable "
            "defaulted to an empty string instead")


# ---------------------------------------------------------------------------
# 3. Pipelines that hide failures
# ---------------------------------------------------------------------------
def test_no_masked_exit_codes_in_workflows():
    """A failing command must not be silently absorbed.

    Allowed: an explicit ``if ...; then`` branch, ``|| true`` on genuinely
    best-effort telemetry steps, or a pipeline that sets ``pipefail``.
    Forbidden: piping a checker through ``tail``/``head``/``grep`` without
    ``set -o pipefail`` in the same step.
    """
    offenders = []
    piped = re.compile(r"python3? -m pytest[^|\n]*\|\s*(tail|head|grep)")
    for wf in (ROOT / ".github" / "workflows").glob("*.yml"):
        text = wf.read_text(encoding="utf-8")
        if not piped.search(text):
            continue
        # pipefail must be set inside the same workflow file.
        if "set -o pipefail" in text or "shell: bash" in text.replace("bash -e", "") and "pipefail" in text:
            continue
        offenders.append(wf.name)
    assert offenders == [], f"pytest output piped without pipefail: {offenders}"

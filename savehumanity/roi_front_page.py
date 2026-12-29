"""ROI front page — the tables at the top of README.md, generated, never typed.

Session b6306190 ("Kalshi github 4.0"). The standing ask: make the ROI analysis
simple to read, reproducible, and rank the best signals by ROI, with clear
tables at the beginning of the repository.

This module writes the block between ``<!-- ROI-FRONT-PAGE:START -->`` and
``<!-- ROI-FRONT-PAGE:END -->`` in ``README.md``. Every number in the block is
read from two committed JSON artifacts; nothing is copied by hand:

* ``data/roi_rankings__sh6cae3694.json``  — the ROI payload (ROI_ANALYSIS).
* ``data/roi/signal_roi_latest.json``      — the independent signal_roi module,
  used for the cross-check and the category coverage table.

Pure read + text. No database access, no network, no keys, no orders.

    python3 -m savehumanity.roi_front_page            # rewrite the README block
    python3 -m savehumanity.roi_front_page --check    # exit 1 if README is stale

Statistics: the p-value is a two-sided Student-t test that the mean one-contract
net P&L per settled signal is zero (exact t distribution via the regularised
incomplete beta function; no SciPy needed). It is shown for groups with n >= 30
only; smaller groups are labelled DIRECTIONAL and are never read as evidence.
"""
from __future__ import annotations

import argparse
import json
import math
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROI_JSON = ROOT / "data" / "roi_rankings__sh6cae3694.json"
SIGNAL_ROI_JSON = ROOT / "data" / "roi" / "signal_roi_latest.json"
README = ROOT / "README.md"

START = "<!-- ROI-FRONT-PAGE:START -->"
END = "<!-- ROI-FRONT-PAGE:END -->"
MIN_N = 30          # below this a group is DIRECTIONAL, not evidence
TOP_N = 10          # best signals shown
BOTTOM_N = 5        # worst signals shown
GRID_TOP = 5        # gate configurations shown


# ---------------------------------------------------------------------------
# statistics (pure)
# ---------------------------------------------------------------------------

def _betacf(a: float, b: float, x: float, max_iter: int = 400, eps: float = 3e-14) -> float:
    """Continued fraction for the regularised incomplete beta (Lentz's method)."""
    tiny = 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < tiny:
        d = tiny
    d = 1.0 / d
    h = d
    for m in range(1, max_iter + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        d = tiny if abs(d) < tiny else d
        c = 1.0 + aa / c
        c = tiny if abs(c) < tiny else c
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        d = tiny if abs(d) < tiny else d
        c = 1.0 + aa / c
        c = tiny if abs(c) < tiny else c
        d = 1.0 / d
        de = d * c
        h *= de
        if abs(de - 1.0) < eps:
            break
    return h


def _betai(a: float, b: float, x: float) -> float:
    """Regularised incomplete beta I_x(a, b)."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    lbt = (math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
           + a * math.log(x) + b * math.log(1.0 - x))
    if x < (a + 1.0) / (a + b + 2.0):
        return math.exp(lbt) * _betacf(a, b, x) / a
    return 1.0 - math.exp(lbt) * _betacf(b, a, 1.0 - x) / b


def t_two_sided_p(t: float, df: int) -> float:
    """Exact two-sided Student-t p-value."""
    if df <= 0:
        return float("nan")
    x = df / (df + t * t)
    return _betai(df / 2.0, 0.5, x)


def mean_zero_p(values: list[float]) -> float | None:
    """Two-sided one-sample t-test of mean == 0. None when undefined."""
    n = len(values)
    if n < 2:
        return None
    sd = statistics.stdev(values)
    if sd == 0:
        return None
    t = statistics.fmean(values) / (sd / math.sqrt(n))
    return t_two_sided_p(t, n - 1)


def roi_pct(net: float, cost: float) -> float | None:
    if cost is None or cost <= 0:
        return None
    return round(100.0 * net / cost, 2)


def slice_stats(rows: list[dict]) -> dict:
    """Ladder economics + one-contract significance for a group of settled rows."""
    staked = [r for r in rows if r.get("ladder")]
    cost = round(sum(r["ladder"]["cost_usd"] for r in staked), 2)
    net = round(sum(r["ladder"]["net_pnl_usd"] for r in staked), 2)
    n = len(rows)
    wins = sum(1 for r in rows if r.get("win"))
    one = [float(r["one_contract_net_usd"]) for r in rows]
    return {
        "n": n,
        "staked": len(staked),
        "wins": wins,
        "win_rate": (wins / n) if n else None,
        "cost": cost,
        "net": net,
        "roi": roi_pct(net, cost),
        "p": (mean_zero_p(one) if n >= MIN_N else None),
        "directional": n < MIN_N,
    }


# ---------------------------------------------------------------------------
# formatting (pure)
# ---------------------------------------------------------------------------

def cell(value) -> str:
    """Escape a value for a Markdown table cell (a bare '|' breaks the table)."""
    return str(value).replace("|", "\\|").replace("\n", " ")


def _pct(v, digits: int = 1, signed: bool = True) -> str:
    if v is None:
        return "n/a"
    return f"{v:+.{digits}f}%" if signed else f"{v:.{digits}f}%"


def _usd(v, signed: bool = True) -> str:
    if v is None:
        return "n/a"
    if not signed:
        return f"${v:.2f}"
    return f"{'+' if v >= 0 else '-'}${abs(v):.2f}"


def _p(v) -> str:
    if v is None:
        return "—"
    return "<0.001" if v < 0.001 else f"{v:.3f}"


def _verdict(s: dict) -> str:
    return "DIRECTIONAL (n<30)" if s["directional"] else "RANKED (n≥30)"


def _table(headers: list[str], rows: list[list], numeric: tuple[int, ...] = ()) -> list[str]:
    """GitHub-flavoured table. Only the indices in `numeric` are right-aligned."""
    out = ["| " + " | ".join(headers) + " |",
           "|" + "|".join("---:" if i in numeric else "---" for i in range(len(headers))) + "|"]
    for r in rows:
        out.append("| " + " | ".join(cell(c) for c in r) + " |")
    return out


def _sort_groups(groups: list[tuple[str, dict]]) -> list[tuple[str, dict]]:
    """Real rankings first (n>=30), then by ROI descending, then name.
    Unknown ROI (nothing staked) sorts last inside its band."""
    def key(item):
        name, s = item
        roi = s["roi"] if s["roi"] is not None else -1e18
        return (s["directional"], -roi, name)
    return sorted(groups, key=key)


# ---------------------------------------------------------------------------
# block builder
# ---------------------------------------------------------------------------

def _settled_rows(payload: dict) -> list[dict]:
    return sorted(payload["settled_signals"], key=lambda r: r["rank"])


def _group(rows: list[dict], keyfn) -> list[tuple[str, dict]]:
    buckets: dict[str, list[dict]] = {}
    for r in rows:
        buckets.setdefault(str(keyfn(r)), []).append(r)
    return [(k, slice_stats(v)) for k, v in buckets.items()]


def headline_rows(payload: dict) -> tuple[list[list], dict]:
    """R1..R5 headline table. Returns (table rows, key numbers for the bottom line)."""
    h = payload["headline"]
    rows = _settled_rows(payload)
    hold = [t for t in payload["demo_trades"] if t.get("hold_net_usd") is not None]
    hold_cost = round(sum((t["contracts"] or 0) * (t["price_usd"] or 0) for t in hold), 2)
    one_cost = round(sum(float(r["price_usd"]) for r in rows), 2)
    one_net = float(h["one_contract_net_total_usd"])
    one_stats = slice_stats(rows)
    one_p = mean_zero_p([float(r["one_contract_net_usd"]) for r in rows])
    sb, al = h["stored_bet"], h["all_settled_ladder"]
    table = [
        ["R1", "Recorded demo trades (closed, exit P&L stored)",
         h["recorded_trades_n"], "—", _usd(h["recorded_cost_usd"], False), _usd(h["recorded_pnl_usd"]),
         _pct(h["recorded_roi_pct"]), "actual, tiny sample"],
        ["R2", "Same demo trades held to settlement (counterfactual)",
         len(hold), h["hold_to_settlement_wins"], _usd(hold_cost, False),
         _usd(h["hold_to_settlement_net_usd"]), _pct(roi_pct(h["hold_to_settlement_net_usd"], hold_cost)),
         "what they would have made"],
        ["R3", "Signals the system marked BET, replayed at settlement (1-unit ladder)",
         sb["n"], round(sb["win_rate"] * sb["n"]),
         _usd(sb["cost_usd"], False), _usd(sb["net_pnl_usd"]), _pct(sb["roi_pct"]),
         "the system's own picks"],
        ["R4", "Every settled signal, replayed through the same ladder",
         al["n"], round(al["win_rate"] * al["n"]), _usd(al["cost_usd"], False),
         _usd(al["net_pnl_usd"]), _pct(al["roi_pct"]), "all decisions"],
        ["R5", "Baseline: one contract per settled signal, no ladder",
         one_stats["n"], one_stats["wins"], _usd(one_cost, False), _usd(one_net),
         _pct(roi_pct(one_net, one_cost)), f"p={_p(one_p)} (two-sided t)"],
    ]
    keys = {"one_net": one_net, "one_cost": one_cost, "one_roi": roi_pct(one_net, one_cost),
            "one_p": one_p, "one_n": one_stats["n"], "one_win": one_stats["win_rate"],
            "ladder_roi": al["roi_pct"], "ladder_staked": al["staked"],
            "bet": next((s for s in payload["by_decision"] if s["decision"] == "BET"), None),
            "reject": next((s for s in payload["by_decision"] if s["decision"] == "REJECT"), None)}
    return table, keys


def strategy_rows(rows: list[dict]) -> list[list]:
    out = []
    for i, (name, s) in enumerate(_sort_groups(_group(rows, lambda r: r["strategy_id"])), 1):
        out.append([i, f"`{name}`", s["n"], s["staked"], _pct(s["win_rate"] * 100, 1, signed=False),
                    _usd(s["net"]), _pct(s["roi"]), _p(s["p"]), _verdict(s)])
    return out


def signal_rows(rows: list[dict], worst: bool = False) -> list[list]:
    staked = [r for r in rows if r["ladder"]]
    chosen = (sorted(staked, key=lambda r: (r["ladder"]["roi_pct"], r["signal_id"]))[:BOTTOM_N]
              if worst else sorted(rows, key=lambda r: r["rank"])[:TOP_N])
    out = []
    for r in chosen:
        l = r["ladder"]
        out.append([
            r["rank"], f"#{r['signal_id']}", r["date"], f"`{r['ticker']}`", r["decision"],
            f"{r['gates_passed']}/10", f"${r['price_usd']:.2f}", f"${1.00 if r['win'] else 0.00:.2f}",
            l["contracts"] if l else 0, _usd(l["net_pnl_usd"]) if l else "n/a",
            _pct(l["roi_pct"]) if l else "n/a", "WIN" if r["win"] else "loss"])
    return out


def gate_count_rows(rows: list[dict]) -> list[list]:
    groups = _group(rows, lambda r: r["gates_passed"])
    groups.sort(key=lambda kv: -int(kv[0]))
    roi_rank = {name: i for i, (name, _) in enumerate(_sort_groups(groups), 1)}
    out = []
    for name, s in groups:
        out.append([f"{name}/10", s["n"], s["staked"], _pct(s["win_rate"] * 100, 1, signed=False),
                    _usd(s["net"]), _pct(s["roi"]), roi_rank[name], _p(s["p"]), _verdict(s)])
    return out


def decision_rows(rows: list[dict]) -> list[list]:
    out = []
    for name, s in _sort_groups(_group(rows, lambda r: r["decision"])):
        out.append([name, s["n"], s["staked"], _pct(s["win_rate"] * 100, 1, signed=False),
                    _usd(s["net"]), _pct(s["roi"]), _p(s["p"]), _verdict(s)])
    return out


def coverage_rows(sig: dict) -> list[list]:
    cov = sig.get("category_coverage", [])
    out = []
    for c in sorted(cov, key=lambda c: (-(c.get("settled_markets_in_db") or 0), c["category"])):
        if (c.get("settled_markets_in_db") or 0) == 0 and (c.get("signals") or 0) == 0:
            continue
        resolved = c.get("resolved") or 0
        status = {
            "scored": "ROI measured",
            "excluded only": "signals exist, all excluded (no valid price/outcome)",
            "no signals": "NO SIGNALS — no ROI yet",
        }.get(c.get("coverage_gap"), c.get("coverage_gap", "unknown"))
        out.append([c["category"], c.get("settled_markets_in_db", 0), c.get("signals", 0),
                    resolved, c.get("pending", 0), c.get("excluded", 0), status])
    return out


def grid_rows(payload: dict) -> list[list]:
    out = []
    for i, g in enumerate(payload["gate_grid"]["top10"][:GRID_TOP], 1):
        out.append([i, f"`{g['config']}`", g["n_bets"], _pct((g["win_rate"] or 0) * 100, 1, signed=False),
                    _usd(g["net_pnl_usd"]), _pct(g["roi_pct"]),
                    _usd(g["max_drawdown_usd"], signed=False),
                    _p(g["p_value"]), "yes" if g["stable"] else "no"])
    return out


def bottom_line(payload: dict, keys: dict, rows: list[dict]) -> str:
    gg = payload["gate_grid"]
    n_groups_sig = 0
    for keyfn in (lambda r: r["strategy_id"], lambda r: r["gates_passed"],
                  lambda r: r["decision"], lambda r: r["category"]):
        for _, s in _group(rows, keyfn):
            if s["p"] is not None and s["p"] < 0.05:
                n_groups_sig += 1
    bet, rej = keys["bet"], keys["reject"]
    bet_txt = (f"BET: {_pct(bet['roi_pct'])} on {bet['staked']} staked bets (n={bet['n']})"
               if bet else "BET: none")
    rej_txt = (f"REJECT: {_pct(rej['roi_pct'])} on {rej['staked']} staked bets (n={rej['n']})"
               if rej else "REJECT: none")
    return (
        f"Across **{payload['counts']['settled']} settled signals** ({payload['distinct_settled_games']} games, "
        f"{payload['distinct_settled_tickers']} tickers), one contract each made **{_usd(keys['one_net'])}** on "
        f"{_usd(keys['one_cost'], signed=False)} of entry cost: ROI **{_pct(keys['one_roi'])}**, "
        f"p={_p(keys['one_p'])}. The 1-unit ladder replay gives **{_pct(keys['ladder_roi'])}** on "
        f"{keys['ladder_staked']} staked bets; {bet_txt}; {rej_txt}. "
        f"Gate configurations: **{gg['n_stable']} of {gg['n_configs']} STABLE**, "
        f"**{gg['n_bonferroni_significant']} Bonferroni-significant**. "
        f"Groups with n≥30 and p<0.05: **{n_groups_sig}**. "
        f"**No ROI here is evidence of an edge yet** — every row is a hypothesis to test out of sample."
    )


def cross_check(payload: dict, sig: dict | None) -> list[list]:
    cnt = payload["counts"]["settled"]
    one_net = payload["headline"]["one_contract_net_total_usd"]
    if sig is None:
        return [["signal_roi (independent module)", "missing", "—", "—", "run `python3 -m savehumanity.signal_roi`"]]
    t = sig["totals"]
    rs = payload["headline"]
    one_cost = round(sum(float(r["price_usd"]) for r in payload["settled_signals"]), 2)
    p_primary = mean_zero_p([float(r["one_contract_net_usd"]) for r in payload["settled_signals"]])
    return [
        ["settled signals", cnt, t["n"], "AGREE" if t["n"] == cnt else "MISMATCH",
         "same verified outcomes"],
        ["one-contract net P&L", _usd(rs["one_contract_net_total_usd"]), _usd(t["pnl_usd"]),
         "AGREE" if abs(t["pnl_usd"] - rs["one_contract_net_total_usd"]) < 0.005 else "MISMATCH",
         "same rule: 1 contract, verified outcome, fee ASSUMED"],
        ["one-contract ROI", _pct(roi_pct(rs["one_contract_net_total_usd"], one_cost)), _pct(t.get("roi", 0) * 100),
         "EXPLAINED", "denominator: entry cost here vs entry cost + fee in signal_roi"],
        ["p-value (two-sided)", _p(p_primary), _p(t.get("p_value")),
         "EXPLAINED", "exact t (df=n−1) here vs normal approximation in signal_roi"],
    ]


def build_block(payload: dict, sig: dict | None) -> str:
    rows = _settled_rows(payload)
    head, keys = headline_rows(payload)
    L: list[str] = []
    A = L.append

    A("## START HERE — ROI at a glance")
    A("")
    A(f"_Generated from committed artifacts (`data/roi_rankings__sh6cae3694.json`, "
      f"`data/roi/signal_roi_latest.json`) by `python3 -m savehumanity.roi_front_page`. "
      f"Data run: {payload['ran_at_iso']} (UTC). Kalshi **demo** only — no real money._")
    A("")
    A(f"**Bottom line.** {bottom_line(payload, keys, rows)}")
    A("")
    A("**How to read the tables.** `n` = settled signals with a verified YES/NO outcome. "
      "`Staked` = bets the 1-unit confidence ladder would have funded. **ROI** = net P&L ÷ entry cost "
      "(contracts × entry price). The fee, an ASSUMED 7%×price×(1−price) per contract, is charged inside "
      "the P&L and not added to the denominator (`signal_roi` adds it to the denominator, which moves its "
      "one-contract ROI by a few tenths of a point; see §8). **DIRECTIONAL** = fewer than 30 "
      "settled signals: a hypothesis, never evidence. `p` = two-sided t-test that the average "
      "one-contract P&L is zero (shown for n≥30 only). Full method: `reports/ROI_ANALYSIS.md`.")
    A("")

    A("### 1. Headline — what happened vs what would have happened")
    A("")
    for line in _table(["Lens", "What it measures", "n", "Wins", "Cost", "Net P&L", "ROI", "Read it as"], head,
                       numeric=(2, 3, 4, 5, 6)):
        A(line)
    A("")
    A("R1 is literal demo profit; R2 re-prices the same trades at settlement; R3/R4 are what the "
      "staking ladder would have done; R5 is the unit-free baseline. Never mix them.")
    A("")

    A("### 2. Strategies ranked by ROI")
    A("")
    for line in _table(["Rank", "Strategy", "n", "Staked", "Win %", "Net P&L", "ROI", "p", "Verdict"],
                       strategy_rows(rows), numeric=(0, 2, 3, 4, 5, 6, 7)):
        A(line)
    A("")

    A(f"### 3. Best signals ranked by ROI — top {TOP_N} of {payload['counts']['settled']} settled")
    A("")
    cols = ["Rank", "Signal", "Date", "Ticker", "Decision", "Gates", "Entry", "Exit (settle)",
            "Contracts", "Net P&L", "ROI", "Result"]
    for line in _table(cols, signal_rows(rows), numeric=(0, 5, 6, 7, 8, 9, 10)):
        A(line)
    A("")
    A(f"**Worst {BOTTOM_N} staked signals** (so the losers are visible too):")
    A("")
    for line in _table(cols, signal_rows(rows, worst=True), numeric=(0, 5, 6, 7, 8, 9, 10)):
        A(line)
    A("")
    dd = payload["settled_dedup_per_ticker"]
    A("Single signals with cheap contracts can show very large ROI %: read `Contracts` and "
      "`Net P&L` before believing a row. Entry and exit are per-contract prices; exit is the "
      "verified settlement value ($1.00 YES wins, $0.00 otherwise). The same ticker can appear "
      "more than once because the system re-emits a signal across cycles and each emission is scored "
      f"separately. Keeping only the best row per ticker gives **{dd['n_bets']} bets, "
      f"{_pct(dd['roi_pct'])} ROI** (see `reports/ROI_ANALYSIS.md` §2).")
    A("")

    A("### 4. Performance by validation-gate count")
    A("")
    A("Gates passed out of the 10 validation gates each signal was checked against (`gates_passed`). "
      "`ROI rank` orders groups by ROI; the gate count itself is shown in order.")
    A("")
    for line in _table(["Gates passed", "n", "Staked", "Win %", "Net P&L", "ROI", "ROI rank", "p", "Verdict"],
                       gate_count_rows(rows), numeric=(1, 2, 3, 4, 5, 6, 7)):
        A(line)
    A("")

    A("### 5. The system's own gate decision — BET vs REJECT")
    A("")
    for line in _table(["Decision", "n", "Staked", "Win %", "Net P&L", "ROI", "p", "Verdict"],
                       decision_rows(rows), numeric=(1, 2, 3, 4, 5, 6)):
        A(line)
    A("")

    A("### 6. Category and sport coverage — where ROI exists and where it does not")
    A("")
    A("`settled markets in DB` is the historical market universe available to score; `signals` is what "
      "the model emitted for it. A category with signals but zero resolved rows has no ROI yet.")
    A("")
    cov = coverage_rows(sig or {})
    for line in _table(["Category", "Settled markets in DB", "Signals", "Resolved (scored)", "Pending",
                        "Excluded", "Status"], cov, numeric=(1, 2, 3, 4, 5)):
        A(line)
    A("")

    A(f"### 7. Gate configurations — top {GRID_TOP} of {payload['gate_grid']['n_configs']} frozen configs")
    A("")
    A(f"Frozen before outcomes were joined. **{payload['gate_grid']['n_stable']} STABLE, "
      f"{payload['gate_grid']['n_bonferroni_significant']} Bonferroni-significant** "
      f"(α={payload['gate_grid']['bonferroni_alpha']:.6f}). The config key reads: gate set | edge rule | "
      f"edge threshold | disagreement limit | price band. The top rows are the same few games seen "
      f"through several configs, so they are not independent evidence.")
    A("")
    for line in _table(["Rank", "Config", "Bets", "Win %", "Net P&L", "ROI", "Max drawdown", "p", "STABLE"],
                       grid_rows(payload), numeric=(0, 2, 3, 4, 5, 6, 7)):
        A(line)
    A("")

    A("### 8. Cross-check and reproduce it yourself")
    A("")
    A("Two independent code paths compute the same settled set. Both must agree:")
    A("")
    for line in _table(["Check", "Primary (ROI analysis)", "Cross-check (signal_roi)", "Status", "Note"],
                       cross_check(payload, sig), numeric=(1, 2)):
        A(line)
    A("")
    A("```bash")
    A("pip install -r requirements.txt")
    A("bash scripts/reproduce_roi.sh                       # recompute everything + run the tests")
    A("python3 -m savehumanity.roi_rank__sh6cae3694 --check   # ROI analysis: REPRODUCE OK / FAILED")
    A("python3 -m savehumanity.signal_roi --verify            # cross-check: REPRODUCTION MATCH / FAILED")
    A("python3 -m savehumanity.roi_front_page --check         # these tables match the artifacts")
    A("python3 -m savehumanity.signal_roi --explain <id>      # trace one signal end to end")
    A("```")
    A("")
    fp = payload
    A(f"Fingerprints (pass/fail = `payload_sha256`): input `{fp['input_fingerprint'][:16]}…` "
      f"(rows consumed) · result `{fp['result_fingerprint'][:16]}…` (numbers) · "
      f"payload `{fp['payload_sha256'][:16]}…`. Raw database byte hashes are informational only: the DB "
      f"gains price ticks every cycle, and those do not change any ROI number.")
    A("")
    A("Full method, every table, the exclusions and the limits: `reports/ROI_ANALYSIS.md` · "
      "`reports/SIGNAL_ROI_RANKING.md` · `LIMITATIONS_AND_FLAGGED_REVIEW.md`.")
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------------------
# README splice + CLI
# ---------------------------------------------------------------------------

def _splice(readme_text: str, block: str) -> str:
    if START not in readme_text or END not in readme_text:
        raise SystemExit(f"README markers not found: {START} … {END}")
    head, rest = readme_text.split(START, 1)
    _, tail = rest.split(END, 1)
    return f"{head}{START}\n{block}{END}{tail}"


def _extract(readme_text: str) -> str:
    _, rest = readme_text.split(START, 1)
    body, _ = rest.split(END, 1)
    return body.strip("\n")


def load_inputs(roi_json: Path = ROI_JSON, sig_json: Path = SIGNAL_ROI_JSON) -> tuple[dict, dict | None]:
    payload = json.loads(roi_json.read_text(encoding="utf-8"))
    sig = json.loads(sig_json.read_text(encoding="utf-8")) if sig_json.exists() else None
    return payload, sig


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Regenerate (or --check) the ROI tables at the top of README.md.")
    ap.add_argument("--readme", type=Path, default=README)
    ap.add_argument("--roi-json", type=Path, default=ROI_JSON)
    ap.add_argument("--signal-json", type=Path, default=SIGNAL_ROI_JSON)
    ap.add_argument("--check", action="store_true", help="exit 1 if the README block is stale")
    args = ap.parse_args(argv)

    payload, sig = load_inputs(args.roi_json, args.signal_json)
    block = build_block(payload, sig)
    text = args.readme.read_text(encoding="utf-8")
    if args.check:
        if _extract(text) != block.strip("\n"):
            print("ROI FRONT PAGE STALE: README block does not match the committed artifacts.")
            print("Regenerate with `python3 -m savehumanity.roi_front_page` and commit README.md.")
            return 1
        print("ROI FRONT PAGE OK: README tables match the committed artifacts.")
        return 0
    args.readme.write_text(_splice(text, block), encoding="utf-8", newline="\n")
    print(f"wrote ROI front page into {args.readme}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

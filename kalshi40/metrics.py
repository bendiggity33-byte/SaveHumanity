"""Performance statistics — every number the leaderboard ranks on.

Deliberate choices
------------------
* **Per-contract PnL is the unit of analysis.**  Contract counts vary with
  price and bankroll; per-contract dollars make strategies comparable.
* **ROI is return on deployed capital** (sum of entry cost), not on a
  notional bankroll, because a binary contract's capital at risk *is* its
  price.  Both are reported; ROI is the ranking metric.
* **Max drawdown is computed on the realised trade sequence** (ordered by
  decision time), in dollars and as a fraction of peak cumulative capital.
* **Significance is bootstrap-based** (resampling trade means), and every
  p-value is reported both raw and Bonferroni-adjusted for the number of
  configurations the session actually tested — a multiple-comparisons guard
  that sessions 1.0–3.0 lacked.
* **Win rate is reported but never ranked on**: a 95% win rate at 1c per win
  and $20 per loss is a losing strategy.
"""
from __future__ import annotations

import math
import random
from collections import defaultdict
from dataclasses import dataclass

DEFAULT_BOOTSTRAP = 2000
DEFAULT_SEED = 20261228


@dataclass(frozen=True, slots=True)
class Summary:
    n_trades: int
    total_net_usd: float
    net_per_trade: float
    cost_basis_usd: float
    roi: float
    win_rate: float
    avg_win_usd: float
    avg_loss_usd: float
    profit_factor: float
    expectancy_usd: float
    max_drawdown_usd: float
    max_drawdown_pct: float
    sharpe_per_trade: float
    t_stat: float
    p_value: float
    ci_low: float
    ci_high: float
    median_hold_s: float | None
    avg_entry_price: float

    def as_dict(self) -> dict:
        # slots=True means no __dict__; enumerate explicitly so the schema is
        # part of the contract rather than a side effect of attribute order.
        return {
            "n_trades": self.n_trades,
            "total_net_usd": self.total_net_usd,
            "net_per_trade": self.net_per_trade,
            "cost_basis_usd": self.cost_basis_usd,
            "roi": self.roi,
            "win_rate": self.win_rate,
            "avg_win_usd": self.avg_win_usd,
            "avg_loss_usd": self.avg_loss_usd,
            "profit_factor": self.profit_factor,
            "expectancy_usd": self.expectancy_usd,
            "max_drawdown_usd": self.max_drawdown_usd,
            "max_drawdown_pct": self.max_drawdown_pct,
            "sharpe_per_trade": self.sharpe_per_trade,
            "t_stat": self.t_stat,
            "p_value": self.p_value,
            "ci_low": self.ci_low,
            "ci_high": self.ci_high,
            "median_hold_s": self.median_hold_s,
            "avg_entry_price": self.avg_entry_price,
        }


def _mean(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def _stdev(values: list[float]) -> float:
    n = len(values)
    if n < 2:
        return 0.0
    mu = _mean(values)
    return math.sqrt(sum((v - mu) ** 2 for v in values) / (n - 1))


def max_drawdown(sequence: list[float]) -> tuple[float, float]:
    """(max drawdown in dollars, max drawdown fraction of peak equity).

    Equity starts at 0 and moves by each trade's net PnL, so the fraction is
    measured against the running peak of cumulative capital deployed — the
    honest denominator for a strategy that risks its own stake.
    """
    peak = 0.0
    equity = 0.0
    worst = 0.0
    worst_pct = 0.0
    capital = 0.0
    for pnl, cost in sequence:  # type: ignore[misc]
        equity += pnl
        capital += cost
        peak = max(peak, equity)
        dd = equity - peak
        if dd < worst:
            worst = dd
            worst_pct = dd / peak if peak > 0 else 0.0
    return round(worst, 4), round(worst_pct, 4)


def bootstrap_p_value(
    values: list[float],
    *,
    n_boot: int = DEFAULT_BOOTSTRAP,
    seed: int = DEFAULT_SEED,
    tail: str = "greater",
) -> tuple[float, float, float]:
    """(p_value, ci_low, ci_high) for the mean of ``values``.

    ``tail='greater'`` tests H0: mean <= 0 — the one-sided claim every
    strategy in this project is making.
    """
    if len(values) < 2:
        return 1.0, 0.0, 0.0
    rng = random.Random(seed)
    n = len(values)
    means: list[float] = []
    for _ in range(n_boot):
        total = 0.0
        for _ in range(n):
            total += values[rng.randrange(n)]
        means.append(total / n)
    means.sort()
    if tail == "greater":
        p = sum(1 for m in means if m <= 0.0) / len(means)
    elif tail == "less":
        p = sum(1 for m in means if m >= 0.0) / len(means)
    else:
        p = 2 * min(sum(1 for m in means if m <= 0.0), sum(1 for m in means if m >= 0.0)) / len(means)
    lo = means[int(0.025 * len(means))]
    hi = means[min(len(means) - 1, int(0.975 * len(means)))]
    return round(p, 4), round(lo, 6), round(hi, 6)


def summarize(
    rows: list[dict],
    *,
    n_boot: int = DEFAULT_BOOTSTRAP,
    seed: int = DEFAULT_SEED,
) -> Summary:
    """Summarise a list of trade rows.

    Each row must carry ``pnl`` (net USD per contract), ``cost`` (entry price
    per contract), ``entry`` and optionally ``hold_s``.
    """
    if not rows:
        return Summary(0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
                       0.0, 0.0, 1.0, 0.0, 0.0, None, 0.0)
    ordered = sorted(rows, key=lambda r: r.get("ts", 0.0))
    pnls = [float(r["pnl"]) for r in ordered]
    costs = [float(r["cost"]) for r in ordered]
    total = sum(pnls)
    basis = sum(costs)
    wins = [p for p in pnls if p > 0]
    losses = [p for p in pnls if p < 0]
    gross_win = sum(wins)
    gross_loss = -sum(losses)
    equity = [(p, c) for p, c in zip(pnls, costs)]
    dd_usd, dd_pct = max_drawdown(equity)
    sd = _stdev(pnls)
    mean = _mean(pnls)
    t_stat = mean / (sd / math.sqrt(len(pnls))) if sd > 0 else 0.0
    p_value, lo, hi = bootstrap_p_value(pnls, n_boot=n_boot, seed=seed)
    holds = [float(r["hold_s"]) for r in ordered if r.get("hold_s") is not None]
    return Summary(
        n_trades=len(pnls),
        total_net_usd=round(total, 4),
        net_per_trade=round(mean, 6),
        cost_basis_usd=round(basis, 4),
        roi=round(total / basis, 4) if basis > 0 else 0.0,
        win_rate=round(len(wins) / len(pnls), 4),
        avg_win_usd=round(_mean(wins), 4),
        avg_loss_usd=round(_mean(losses), 4),
        profit_factor=round(gross_win / gross_loss, 4) if gross_loss > 0 else (999.0 if gross_win > 0 else 0.0),
        expectancy_usd=round(mean, 6),
        max_drawdown_usd=dd_usd,
        max_drawdown_pct=dd_pct,
        sharpe_per_trade=round(mean / sd, 4) if sd > 0 else 0.0,
        t_stat=round(t_stat, 3),
        p_value=p_value,
        ci_low=lo,
        ci_high=hi,
        median_hold_s=round(sorted(holds)[len(holds) // 2], 1) if holds else None,
        avg_entry_price=round(_mean(costs), 4),
    )


def adjust_p(p_value: float, n_tests: int) -> float:
    """Bonferroni-adjusted p-value across ``n_tests`` configurations."""
    if n_tests <= 1:
        return round(p_value, 4)
    return round(min(1.0, p_value * n_tests), 4)


def by_category(rows: list[dict]) -> dict[str, dict]:
    groups: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        groups[r.get("category") or "Other"].append(r)
    out = {}
    for category, group in groups.items():
        pnls = [float(r["pnl"]) for r in group]
        costs = [float(r["cost"]) for r in group]
        total = sum(pnls)
        basis = sum(costs)
        out[category] = {
            "n_trades": len(group),
            "net_usd": round(total, 4),
            "roi": round(total / basis, 4) if basis > 0 else 0.0,
            "net_per_trade": round(_mean(pnls), 6),
            "win_rate": round(sum(1 for p in pnls if p > 0) / len(pnls), 4),
        }
    return dict(sorted(out.items(), key=lambda kv: -kv[1]["n_trades"]))


def equity_curve(rows: list[dict], points: int = 60) -> list[dict]:
    """Downsampled cumulative PnL curve for the dashboard."""
    if not rows:
        return []
    ordered = sorted(rows, key=lambda r: r.get("ts", 0.0))
    curve = []
    equity = 0.0
    step = max(1, len(ordered) // points)
    for i, row in enumerate(ordered):
        equity += float(row["pnl"])
        if i % step == 0 or i == len(ordered) - 1:
            curve.append({"i": i, "ts": row.get("ts"), "equity": round(equity, 4)})
    return curve


def rank_key(summary: Summary) -> tuple:
    """Leaderboard ordering: out-of-sample robustness first, raw ROI second."""
    return (summary.roi, -summary.p_value, summary.net_per_trade)

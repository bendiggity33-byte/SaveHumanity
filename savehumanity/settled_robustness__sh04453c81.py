"""Post-hoc robustness diagnostics for the settled gate sweep (issue #280, session sh04453c81).

These checks are NOT part of the pre-registered verdict. They were added after the v2 run to test
whether a pre-registered SUPPORTED label survives scrutiny. They never change a verdict; they
only report concentration, sign stability across TRAIN/TEST, and clustering.

Reads the same committed artifacts as settled_analysis__sh04453c81 and writes:
  data/settled_history/posthoc_robustness__sh04453c81.json
  reports/SETTLED_ROBUSTNESS__sh04453c81.md
"""
from __future__ import annotations

import collections
import datetime as dt
import json
import os
import random

from savehumanity import settled_analysis__sh04453c81 as A

HORIZON = A.PRIMARY_HORIZON
OUT_JSON = "data/settled_history/posthoc_robustness__sh04453c81.json"
OUT_MD = "reports/SETTLED_ROBUSTNESS__sh04453c81.md"
CLUSTER_BOOT_N = 4000


def _day(epoch: int) -> str:
    return dt.datetime.fromtimestamp(epoch, dt.timezone.utc).strftime("%Y-%m-%d")


def trades_detailed(records, strategy: str, k: int, q=None):
    """Same trade rule as the analysis module, but keeps day, category and series for clustering."""
    out = []
    for r in records:
        p = A.propose(strategy, r, q)
        if p is None:
            continue
        side, cost = p
        if cost <= 0 or not A.gates_pass(r, cost, HORIZON, k):
            continue
        win = (side == "YES" and r["yes"]) or (side == "NO" and not r["yes"])
        payout = 1.0 if win else 0.0
        out.append({"day": _day(r["close_epoch"]), "category": r["category"], "ticker": r["ticker"],
                    "win": bool(win), "cost": cost, "net": payout - cost})
    return out


def day_cluster_ci(trades, n_boot: int = CLUSTER_BOOT_N, seed: int = 1):
    """Bootstrap the mean net per contract by resampling whole calendar days.

    Returns (lo, hi) for a 95% interval, or (None, None) when there are fewer than 3 days,
    because the interval is not estimable then.
    """
    days = sorted({t["day"] for t in trades})
    if len(days) < 3:
        return None, None
    by_day = {d: [t["net"] for t in trades if t["day"] == d] for d in days}
    rng = random.Random(seed)
    means = []
    for _ in range(n_boot):
        vals = []
        for d in (rng.choice(days) for _ in days):
            vals.extend(by_day[d])
        means.append(sum(vals) / len(vals))
    means.sort()
    return means[int(0.025 * n_boot)], means[min(n_boot - 1, int(0.975 * n_boot))]


def summarise_split(trades) -> dict:
    n = len(trades)
    if n == 0:
        return {"n": 0}
    lo, hi = day_cluster_ci(trades)
    losers = [t for t in trades if not t["win"]]
    return {
        "n": n,
        "win_rate": round(sum(t["win"] for t in trades) / n, 4),
        "losses": len(losers),
        "mean_net_per_contract": round(sum(t["net"] for t in trades) / n, 4),
        "mean_cost": round(sum(t["cost"] for t in trades) / n, 4),
        "days": dict(sorted(collections.Counter(t["day"] for t in trades).items())),
        "mean_net_by_day": {d: round(sum(t["net"] for t in trades if t["day"] == d)
                                     / sum(1 for t in trades if t["day"] == d), 4)
                            for d in sorted({t["day"] for t in trades})},
        "category_share": {c: round(v / n, 4) for c, v in
                           sorted(collections.Counter(t["category"] for t in trades).items(),
                                  key=lambda kv: -kv[1])},
        "loss_categories": dict(collections.Counter(t["category"] for t in losers)),
        "day_cluster_ci95": [None if lo is None else round(lo, 4),
                             None if hi is None else round(hi, 4)],
    }


def run(root: str = ".") -> dict:
    records, _ = A.load_universe(root, HORIZON)
    train, test = A.split_train_test(records)
    q, _counts = A.fit_calibration(train)
    result = {"horizon_min": HORIZON, "train_days": sorted({_day(r["close_epoch"]) for r in train}),
              "test_days": sorted({_day(r["close_epoch"]) for r in test}),
              "note": "Post-hoc diagnostics. Not part of the frozen verdict.", "strategies": {}}
    for strategy in A.STRATEGIES:
        result["strategies"][strategy] = {}
        for k in (0, 1, 3):
            tr = trades_detailed(train, strategy, k, q)
            te = trades_detailed(test, strategy, k, q)
            result["strategies"][strategy][f"k={k}"] = {"train": summarise_split(tr),
                                                        "test": summarise_split(te)}
    with open(os.path.join(root, OUT_JSON), "w") as f:
        json.dump(result, f, indent=2, sort_keys=True)
    _write_md(root, result)
    return result


def _write_md(root: str, res: dict) -> None:
    L = ["# Post-hoc robustness — settled gate sweep (issue #280, sh04453c81)", "",
         "_Diagnostics added after the v2 run. They are NOT part of the frozen verdict and do not change it._", "",
         f"- TRAIN days: {', '.join(res['train_days'])}",
         f"- TEST days: {', '.join(res['test_days'])}",
         "- Day-cluster CI: resamples whole calendar days. Not estimable with fewer than 3 days.", "",
         "| Strategy | k | split | n | win rate | losses | mean net/contract | day-cluster 95% CI | Sports share | days |",
         "|---|---:|---|---:|---:|---:|---:|---|---:|---|"]
    for strategy, by_k in res["strategies"].items():
        for kname, splits in by_k.items():
            for split in ("train", "test"):
                s = splits[split]
                if s["n"] == 0:
                    L.append(f"| {strategy} | {kname[2:]} | {split} | 0 | | | | | | |")
                    continue
                ci = s["day_cluster_ci95"]
                cis = "n/a (<3 days)" if ci[0] is None else f"[{ci[0]}, {ci[1]}]"
                sports = s["category_share"].get("Sports", 0.0)
                L.append(f"| {strategy} | {kname[2:]} | {split} | {s['n']} | {s['win_rate']} | {s['losses']} | "
                         f"{s['mean_net_per_contract']} | {cis} | {sports} | "
                         f"{', '.join(f'{d}:{c}' for d, c in s['days'].items())} |")
    L += ["", "## Reading these numbers", "",
          "- A SUPPORTED label needs the sign to hold in TRAIN as well as TEST for it to be called stable. The frozen rule does not require that; this table shows whether it holds.",
          "- Where the TEST window covers fewer than 3 days, the clustered interval is not estimable, and the iid bootstrap in the main report is the only interval, which overstates precision if markets close in batches.",
          "- Gate concentration: check whether TEST trades come from one category before reading a win rate as a property of the market."]
    with open(os.path.join(root, OUT_MD), "w") as f:
        f.write("\n".join(L) + "\n")


if __name__ == "__main__":
    res = run(".")
    print(json.dumps({"ok": True, "json": OUT_JSON, "md": OUT_MD,
                      "strategies": list(res["strategies"])}))

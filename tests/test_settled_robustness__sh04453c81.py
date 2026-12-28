"""Tests for the post-hoc robustness diagnostics (sh04453c81). Offline, synthetic data only."""
from savehumanity import settled_robustness__sh04453c81 as R


def _t(day, net, cat="Sports"):
    return {"day": day, "category": cat, "ticker": f"T-{day}-{net}", "win": net > 0,
            "cost": 0.9, "net": net}


def test_day_cluster_ci_not_estimable_with_two_days():
    trades = [_t("2026-12-27", 0.05), _t("2026-12-28", 0.05)]
    assert R.day_cluster_ci(trades) == (None, None)


def test_day_cluster_ci_widens_when_one_day_drives_the_result():
    # Same pooled mean, but one day carries all the edge: day-clustering must widen the interval.
    spread = [_t(f"2026-12-{d:02d}", 0.02) for d in range(18, 28) for _ in range(5)]
    lumpy = ([_t("2026-12-27", 0.5) for _ in range(5)]
             + [_t(f"2026-12-{d:02d}", -0.0) for d in range(18, 27) for _ in range(5)])
    lo1, hi1 = R.day_cluster_ci(spread, n_boot=2000)
    lo2, hi2 = R.day_cluster_ci(lumpy, n_boot=2000)
    assert lo1 is not None and lo2 is not None
    assert (hi2 - lo2) > (hi1 - lo1)


def test_summarise_split_reports_sports_share_and_days():
    trades = [_t("2026-12-27", 0.1), _t("2026-12-28", -0.9, cat="Crypto"), _t("2026-12-28", 0.1)]
    s = R.summarise_split(trades)
    assert s["n"] == 3 and s["losses"] == 1
    assert s["days"] == {"2026-12-27": 1, "2026-12-28": 2}
    assert abs(s["category_share"]["Sports"] - 2 / 3) < 1e-3
    assert s["loss_categories"] == {"Crypto": 1}


def test_summarise_split_empty():
    assert R.summarise_split([]) == {"n": 0}

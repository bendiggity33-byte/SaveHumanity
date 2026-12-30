"""Expanded-sports coverage: registry, research models, read-only audits.

Session arena/3ab8efc1-savehumanity (2026-12-30). Owner ask: expand coverage
to NHL, soccer, tennis, golf, MMA, cricket, boxing, rugby — improving and
making recommended changes — while (a) never placing/cancelling/hedging an
order, (b) making sure every trade correlates to a position (signal + open
exposure), and (c) never hedging a position to reduce risk.

Coordination (read first — three prior sessions claimed this scope):
  * #376 arena/688f5eaf owns the original claim (sport_coverage.py etc.) but
    its branch was never pushed; status needs-review.
  * #377 arena/b682dfa8 owns the trades<->positions guard. That guard is
    cherry-picked onto this branch (commit 3035d04) — import
    ``savehumanity.position_guard_b682dfa8`` for order-path enforcement.
    This module does NOT duplicate it; the position classifier below is the
    soccer/3-way complement (payoff vectors over all outcome legs).
  * #386 arena/71904ce6 claims a parallel implementation (sport_expansion.py).
    Filenames here carry the __3ab8efc1 suffix so the integrator can merge
    or drop this lane without file collisions. Canonical-partner hunks
    (config.py / estimators.py / collectors.py) are tiny, additive, and
    commented with their DB evidence for easy dedupe against #376/#386.

Enablement honesty: every sport below starts RESEARCH_ONLY. Stored markets
exist for NHL/soccer/tennis/cricket (+1-8 rows each for golf/rugby/boxing)
but games/team_stats for them are zero in the tracked DB, so the canonical
provenance gate correctly fails closed — projections only, no BET path —
until a Tier-A/B collector lands per sport (see docs/SPORT_EXPANSION__3ab8efc1.md).
MMA has NO evidenced demo-DB series; its taxonomy/models exist but the
registry says so instead of inventing tickers.

Models are pure stdlib functions. Like category_models, they return None
when required inputs are missing instead of fabricating 0.5. Estimator A/B
disagreement is the headline confidence signal, per repo doctrine.
``python -m savehumanity.sport_expansion__3ab8efc1 --db data/savehumanity.db``
prints the read-only coverage + position audit as JSON (mode=ro, no writes).
"""
from __future__ import annotations

import argparse
import json
import math
import random
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from .category_models import poisson_pmf
from .config import Config, categorize_series
from .estimators import norm_cdf
from .db import OPEN_TRADE_STATUSES

# --------------------------------------------------------------------------
# Registry — series evidence is from the tracked DB audit of 2026-12-30
# (data/savehumanity.db, opened mode=ro; market counts recomputed live by
# coverage_audit below, so this table cannot silently go stale on counts).
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class SportSpec:
    key: str
    category: str                      # Config.series_categories label
    structure: str                     # two_way | two_way_ot | three_way_draw | field | bout
    evidenced_game_series: tuple[str, ...]   # *GAME/*MATCH winner series seen in DB
    league_labels: tuple[str, ...]     # games.league / team_stats.league values to expect
    draw_possible: bool
    espn_segment: tuple[str, str] | None   # (sport, league) if confidently known
    margin_sd_prior: float | None      # VERIFY prior (mirrors estimators.MARGIN_SD)
    pyth_prior: float | None           # VERIFY prior (mirrors estimators.PYTH_EXPONENT)
    home_goal_factor: float | None     # goals sports: multiplicative home edge (VERIFY)
    dixon_coles_rho: float = 0.0
    note: str = ""


SPORT_REGISTRY: dict[str, SportSpec] = {
    "NHL": SportSpec(
        key="NHL", category="NHL", structure="two_way_ot",
        evidenced_game_series=("KXNHLGAME",),
        league_labels=("NHL",), draw_possible=False,
        espn_segment=("hockey", "nhl"), margin_sd_prior=2.3, pyth_prior=2.0,
        home_goal_factor=1.05,
        note="Regulation draws go to OT/SO: model regulation goals, then convert "
             "the draw mass with an OT win prob (default 0.52 home, VERIFY)."),
    "Soccer": SportSpec(
        key="Soccer", category="Soccer", structure="three_way_draw",
        evidenced_game_series=(
            "KXEFLL2GAME", "KXBUNDESLIGAGAME", "KXUAEPLGAME", "KXLIGAMXGAME",
            "KXSERIEAGAME", "KXSERIECGAME", "KXLALIGA2GAME", "KXSCOTTISHPREMGAME",
            "KXLALIGAGAME", "KXISRPLGAME", "KXBOTOLAGAME", "KXTHAIL1GAME",
            "KXSAUDIPLGAME", "KXEFLL1GAME", "KXLIGAPORTUGALGAME",
            "KXLIGAPORTUGAL2GAME", "KXALEAGUEWGAME", "KXALEAGUEGAME"),
        league_labels=("Soccer",), draw_possible=True,
        espn_segment=("soccer", "eng.1"), margin_sd_prior=1.3, pyth_prior=1.4,
        home_goal_factor=1.12, dixon_coles_rho=-0.05,
        note="Kalshi soccer GAME events are 3-way (home / TIE / away binary legs). "
             "A binary margin model would misprice the draw; Poisson goals is "
             "the structure-matched family. Per-competition labels TBD."),
    "Tennis": SportSpec(
        key="Tennis", category="Tennis", structure="two_way",
        evidenced_game_series=("KXITFMATCH", "KXITFWMATCH", "KXSIXKINGSMATCH"),
        league_labels=("Tennis",), draw_possible=False,
        espn_segment=("tennis", "atp"), margin_sd_prior=None, pyth_prior=None,
        home_goal_factor=None,
        note="No home advantage (neutral events); server/return point probs drive "
             "point->game->set->match. Surface + best-of format must be inputs."),
    "Golf": SportSpec(
        key="Golf", category="Golf", structure="field",
        evidenced_game_series=("KXPGATOUR",),
        league_labels=("Golf", "PGA Tour"), draw_possible=False,
        espn_segment=("golf", "pga"), margin_sd_prior=None, pyth_prior=None,
        home_goal_factor=None,
        note="Outright-winner contracts are field events (~100+ golfers): a "
             "single-player probability without the field distribution is "
             "meaningless, so the model returns None for it by design."),
    "MMA": SportSpec(
        key="MMA", category="MMA", structure="bout",
        evidenced_game_series=(),  # NO_EVIDENCE in tracked demo DB (2026-12-30)
        league_labels=("MMA", "UFC"), draw_possible=True,
        espn_segment=("mma", "ufc"), margin_sd_prior=None, pyth_prior=None,
        home_goal_factor=None,
        note="No evidenced Kalshi series in the demo DB — taxonomy/models only. "
             "Do not invent tickers; re-audit after the next ingest wave."),
    "Cricket": SportSpec(
        key="Cricket", category="Cricket", structure="two_way",
        evidenced_game_series=("KXT20MATCH", "KXODIMATCH", "KXWT20MATCH", "KXWODIMATCH"),
        league_labels=("Cricket",), draw_possible=False,
        espn_segment=None, margin_sd_prior=None, pyth_prior=None,
        home_goal_factor=None,
        note="Limited-overs only (T20/ODI here). Test/first-class draws and "
             "chase dynamics are out of scope for the Normal-innings model."),
    "Boxing": SportSpec(
        key="Boxing", category="Boxing", structure="bout",
        evidenced_game_series=("KXBOXING",),
        league_labels=("Boxing",), draw_possible=True,
        espn_segment=None, margin_sd_prior=None, pyth_prior=None,
        home_goal_factor=None,
        note="Draws possible (majority draw). Sparse data + judging variance: "
             "wide disagreement bands until finish-rate priors calibrate."),
    "Rugby": SportSpec(
        key="Rugby", category="Rugby", structure="two_way",
        evidenced_game_series=("KXPREMMATCH",),
        league_labels=("Rugby", "Rugby Union", "Rugby League"), draw_possible=True,
        espn_segment=None, margin_sd_prior=13.5, pyth_prior=1.8,
        home_goal_factor=None,
        note="Evidenced series is Premiership Rugby (union). Union vs league "
             "scoring differs (try 5 vs 4 pts) — variant is an explicit input."),
}

# Per-format cricket priors (VERIFY; re-fit on verified finals when they exist).
CRICKET_FORMATS: dict[str, dict] = {
    "T20": {"margin_sd": 30.0, "pyth": 1.6, "home_edge_runs": 8.0, "innings_sd": 38.0},
    "ODI": {"margin_sd": 55.0, "pyth": 1.6, "home_edge_runs": 12.0, "innings_sd": 62.0},
}
RUGBY_VARIANTS: dict[str, dict] = {
    "union": {"margin_sd": 13.5, "pyth": 1.8, "try_points": 5, "pen_points": 3},
    "league": {"margin_sd": 11.0, "pyth": 2.4, "try_points": 4, "pen_points": 2},
}
DRAW_LEGS = {"TIE", "DRAW", "__OTHER__"}
ENABLEMENT = "research_only"  # no sport below may emit bets until its gates pass


def decorate_registry(spec: SportSpec) -> dict:
    return {
        "key": spec.key, "category": spec.category, "structure": spec.structure,
        "evidenced_game_series": list(spec.evidenced_game_series),
        "league_labels": list(spec.league_labels),
        "draw_possible": spec.draw_possible, "espn_segment": spec.espn_segment,
        "margin_sd_prior": spec.margin_sd_prior, "pyth_prior": spec.pyth_prior,
        "home_goal_factor": spec.home_goal_factor,
        "dixon_coles_rho": spec.dixon_coles_rho, "note": spec.note,
        "enablement": ENABLEMENT,
        "evidence_status": ("NO_EVIDENCED_MARKETS" if not spec.evidenced_game_series
                            else "EVIDENCED_SERIES"),
    }


def categorize_ticker(ticker: str, cfg: Config | None = None) -> str:
    """Category for a series/ticker under the canonical Config (incl. the
    2026-12-30 wave that maps KXBOXING/KXPGATOUR/KXPREMMATCH/
    KXSIXKINGSMATCH/KXWODIMATCH/KXSERIEC out of 'Other')."""
    return categorize_series(ticker, cfg or Config())


def disagreement(p_a: float | None, p_b: float | None,
                 p_c: float | None = None) -> float | None:
    vals = [p for p in (p_a, p_b, p_c) if p is not None]
    if p_a is None or p_b is None or len(vals) < 2:
        return None
    return round(max(vals) - min(vals), 4)


# --------------------------------------------------------------------------
# Goals sports (NHL, soccer): independent-Poisson lambdas + Dixon-Coles
# low-score correction. Estimator A = closed-form Poisson grid;
# Estimator B = seeded Monte Carlo on the same lambdas (different machinery,
# shared inputs — disagreement here measures MC/model-form noise, stated
# plainly; a future B should use xG/shot inputs when collectors land).
# --------------------------------------------------------------------------


def _valid_rate(x) -> bool:
    return x is not None and float(x) >= 0 and math.isfinite(float(x))


def _is_finite(x) -> bool:
    """Any finite number (golf scores and per-round margins can be negative)."""
    return x is not None and math.isfinite(float(x))


def goal_lambdas(home_gf, home_ga, away_gf, away_ga, *, home_goal_factor=None,
                 league_mean=None) -> tuple[float, float] | None:
    """Expected goals (home, away) from scoring rates vs league mean.

    lam_home = sqrt(home_gf * away_ga) style geometric blend, normalized so
    a league-average matchup reproduces league_mean/2 per side before the
    home factor. Returns None on missing/non-positive rates.
    """
    vals = (home_gf, home_ga, away_gf, away_ga)
    if not all(_valid_rate(v) and float(v) > 0 for v in vals):
        return None
    lam_h = (float(home_gf) + float(away_ga)) / 2.0
    lam_a = (float(away_gf) + float(home_ga)) / 2.0
    if league_mean:
        scale = float(league_mean) / max((lam_h + lam_a), 1e-9)
        lam_h *= scale
        lam_a *= scale
    factor = float(home_goal_factor) if home_goal_factor is not None else 1.0
    if factor <= 0:
        return None
    # Apply home edge symmetrically in log space so total goals is preserved.
    lam_h *= math.sqrt(factor)
    lam_a /= math.sqrt(factor)
    return lam_h, lam_a


def _dc_tau(x: int, y: int, rho: float, lam_h: float, lam_a: float) -> float:
    """Dixon-Coles low-score correction factor tau(x,y)."""
    if rho == 0.0:
        return 1.0
    if x == 0 and y == 0:
        return 1.0 - lam_h * lam_a * rho
    if x == 0 and y == 1:
        return 1.0 + lam_h * rho
    if x == 1 and y == 0:
        return 1.0 + lam_a * rho
    if x == 1 and y == 1:
        return 1.0 - rho
    return 1.0


def poisson_match_probs(lam_home, lam_away, *, rho: float = 0.0,
                        max_goals: int = 12) -> dict | None:
    """P(home win / draw / away win) under independent Poisson (+DC tau).

    Grid is renormalized over [0..max_goals]^2; the discarded tail mass is
    reported so callers can see truncation instead of trusting silently.
    """
    if not (_valid_rate(lam_home) and _valid_rate(lam_away)):
        return None
    if float(lam_home) <= 0 or float(lam_away) <= 0:
        return None
    lh, la = float(lam_home), float(lam_away)
    ph = pd = pa = total = 0.0
    for x in range(max_goals + 1):
        px = poisson_pmf(x, lh)
        for y in range(max_goals + 1):
            tau = _dc_tau(x, y, float(rho), lh, la)
            if tau <= 0:
                continue
            p = px * poisson_pmf(y, la) * tau
            total += p
            if x > y:
                ph += p
            elif x == y:
                pd += p
            else:
                pa += p
    if total <= 0:
        return None
    return {"p_home_win": ph / total, "p_draw": pd / total,
            "p_away_win": pa / total, "grid_mass": total,
            "lam_home": lh, "lam_away": la, "rho": float(rho)}


def regulation_to_final(probs: dict | None, *, ot_home_win_prob: float = 0.52) -> dict | None:
    """Convert regulation probs to final probs (NHL OT/SO): draw mass splits
    by ot_home_win_prob. Soccer never calls this (draws stand)."""
    if not probs:
        return None
    ot = min(max(float(ot_home_win_prob), 0.0), 1.0)
    return {"p_home_win": probs["p_home_win"] + probs["p_draw"] * ot,
            "p_draw": 0.0,
            "p_away_win": probs["p_away_win"] + probs["p_draw"] * (1.0 - ot)}


def _poisson_draw(rng: random.Random, lam: float) -> int:
    # Knuth sampler; goal lambdas are small (<~8). Guard absurd inputs.
    if lam <= 0:
        return 0
    if lam > 30:
        return max(0, int(round(rng.gauss(lam, math.sqrt(lam)))))
    threshold = math.exp(-lam)
    k, p = 0, 1.0
    while True:
        p *= rng.random()
        if p <= threshold:
            return k
        k += 1


def goals_mc(lam_home, lam_away, *, n_sims: int = 20_000, seed: int = 20261225,
             rho: float = 0.0) -> dict | None:
    """Estimator B: seeded MC over goal counts (rho accepted for parity with
    A but the MC sampler is independent-Poisson; document, don't oversell)."""
    if not (_valid_rate(lam_home) and _valid_rate(lam_away)) or n_sims <= 0:
        return None
    if float(lam_home) <= 0 or float(lam_away) <= 0:
        return None
    rng = random.Random(seed)
    hw = dr = aw = 0
    for _ in range(int(n_sims)):
        x, y = _poisson_draw(rng, float(lam_home)), _poisson_draw(rng, float(lam_away))
        if x > y:
            hw += 1
        elif x == y:
            dr += 1
        else:
            aw += 1
    n = float(n_sims)
    return {"estimator": "B_goals_monte_carlo", "n_sims": int(n_sims), "seed": seed,
            "p_home_win": hw / n, "p_draw": dr / n, "p_away_win": aw / n,
            "mc_stderr": round(math.sqrt(0.25 / n), 5)}


# --------------------------------------------------------------------------
# Margin sports (rugby, limited-overs cricket): Normal margin (A) and a
# scoring-process MC (B). Inputs are per-game rates; missing -> None.
# --------------------------------------------------------------------------


def margin_prob(expected_margin, margin_sd) -> float | None:
    if expected_margin is None or margin_sd is None:
        return None
    if not (_valid_rate(margin_sd) and float(margin_sd) > 0):
        return None
    return norm_cdf(float(expected_margin) / float(margin_sd))


def rugby_expected_margin(home_pf, home_pa, away_pf, away_pa, *, variant: str = "union",
                          home_edge_points: float | None = None) -> float | None:
    """Expected home margin (points) from per-game scoring rates.

    Home edge defaults to the margin-sd-implied value at the sport's
    measured home-win prior — callers with a measured rate should pass
    home_edge_points explicitly (estimators.pinned_home_court_points).
    """
    vals = (home_pf, home_pa, away_pf, away_pa)
    if not all(_valid_rate(v) for v in vals):
        return None
    cfg = RUGBY_VARIANTS.get((variant or "union").lower())
    if cfg is None:
        return None
    edge = cfg["margin_sd"] * 0.18 if home_edge_points is None else float(home_edge_points)  # ~57% home prior, VERIFY
    return ((float(home_pf) + float(away_pa)) / 2.0
            - (float(away_pf) + float(home_pa)) / 2.0) + edge


def rugby_mc(home_tries_lambda, away_tries_lambda, *, variant: str = "union",
             conv_p: float = 0.72, home_pens_lambda: float = 2.0,
             away_pens_lambda: float = 2.0, n_sims: int = 20_000,
             seed: int = 20261225) -> dict | None:
    """Estimator B (rugby): tries ~ Poisson, conversions ~ Binomial(tries),
    penalty goals ~ Poisson; points by variant. Seed-deterministic."""
    cfg = RUGBY_VARIANTS.get((variant or "union").lower())
    if cfg is None or n_sims <= 0:
        return None
    if not all(_valid_rate(v) for v in
               (home_tries_lambda, away_tries_lambda, home_pens_lambda, away_pens_lambda)):
        return None
    if not (0.0 <= float(conv_p) <= 1.0):
        return None
    rng = random.Random(seed)
    hw = dr = aw = 0
    for _ in range(int(n_sims)):
        def points(tries_lam, pens_lam):
            tries = _poisson_draw(rng, float(tries_lam))
            conv = sum(1 for _ in range(tries) if rng.random() < float(conv_p))
            pens = _poisson_draw(rng, float(pens_lam))
            return tries * cfg["try_points"] + conv * 2 + pens * cfg["pen_points"]
        hs, as_ = points(home_tries_lambda, home_pens_lambda), points(away_tries_lambda, away_pens_lambda)
        if hs > as_:
            hw += 1
        elif hs == as_:
            dr += 1
        else:
            aw += 1
    n = float(n_sims)
    return {"estimator": "B_rugby_scoring_mc", "n_sims": int(n_sims), "seed": seed,
            "p_home_win": hw / n, "p_draw": dr / n, "p_away_win": aw / n}


def cricket_expected_margin(home_runs_for, home_runs_against, away_runs_for,
                            away_runs_against, *, fmt: str = "T20") -> float | None:
    cfg = CRICKET_FORMATS.get((fmt or "T20").upper())
    if cfg is None:
        return None
    vals = (home_runs_for, home_runs_against, away_runs_for, away_runs_against)
    if not all(_valid_rate(v) for v in vals):
        return None
    return (((float(home_runs_for) + float(away_runs_against)) / 2.0)
            - ((float(away_runs_for) + float(home_runs_against)) / 2.0)
            + cfg["home_edge_runs"])


def cricket_innings_mc(expected_home_total, expected_away_total, *, fmt: str = "T20",
                       n_sims: int = 20_000, seed: int = 20261225) -> dict | None:
    """Estimator B (limited-overs cricket): independent Normal innings totals.

    Limitation stated plainly: ignoring chase dynamics (wickets in hand,
    required-rate pressure) — a first-pass research model, not a betting one.
    """
    cfg = CRICKET_FORMATS.get((fmt or "T20").upper())
    if cfg is None or n_sims <= 0:
        return None
    if not (_valid_rate(expected_home_total) and _valid_rate(expected_away_total)):
        return None
    rng = random.Random(seed)
    sd = cfg["innings_sd"]
    hw = dr = aw = 0
    for _ in range(int(n_sims)):
        hs = rng.gauss(float(expected_home_total), sd)
        as_ = rng.gauss(float(expected_away_total), sd)
        if hs > as_:
            hw += 1
        elif hs == as_:
            dr += 1
        else:
            aw += 1
    n = float(n_sims)
    return {"estimator": "B_cricket_innings_mc", "n_sims": int(n_sims), "seed": seed,
            "p_home_win": hw / n, "p_draw": dr / n, "p_away_win": aw / n}


# --------------------------------------------------------------------------
# Tennis: serve-parameterized point -> game -> tiebreak -> set -> match.
# Estimator A = closed-form/DP. Estimator B = point-level MC with serve
# alternation (tiebreak serving simplified to alternation; documented).
# --------------------------------------------------------------------------


def _game_win_prob(p_server_wins_point: float) -> float:
    p = min(max(float(p_server_wins_point), 0.0), 1.0)
    q = 1.0 - p
    straight = p ** 4 + 4 * p ** 4 * q + 10 * p ** 4 * q ** 2
    deuce_reach = 20 * p ** 3 * q ** 3
    denom = p * p + q * q
    p_deuce = (p * p / denom) if denom > 0 else 0.5
    return straight + deuce_reach * p_deuce


def _tiebreak_win_prob(p_point: float) -> float:
    p = min(max(float(p_point), 0.0), 1.0)
    q = 1.0 - p
    straight = 0.0
    for k in range(0, 6):  # win 7-(0..5)
        straight += math.comb(6 + k, k) * p ** 7 * q ** k
    reach66 = math.comb(12, 6) * p ** 6 * q ** 6
    denom = p * p + q * q
    p_deuce = (p * p / denom) if denom > 0 else 0.5
    return straight + reach66 * p_deuce


def tennis_set_prob(hold_a: float | None, hold_b: float | None, *,
                    a_serves_first: bool = True) -> float | None:
    """P(A wins a set) given P(A wins point on serve)=hold_a and
    P(B wins point on serve)=hold_b. None on missing/invalid inputs."""
    if hold_a is None or hold_b is None:
        return None
    if not (0.0 <= float(hold_a) <= 1.0 and 0.0 <= float(hold_b) <= 1.0):
        return None
    ha, hb = float(hold_a), float(hold_b)
    p_a_hold = _game_win_prob(ha)          # A serving: A wins game
    p_b_hold = _game_win_prob(hb)          # B serving: B wins game
    p_a_break = 1.0 - p_b_hold             # A returns: A wins game
    p_blend = (ha + (1.0 - hb)) / 2.0      # tiebreak point approx (documented)
    p_tb = _tiebreak_win_prob(p_blend)

    @lru_cache(maxsize=None)
    def f(ga: int, gb: int) -> float:
        if ga >= 6 and ga - gb >= 2:
            return 1.0
        if gb >= 6 and gb - ga >= 2:
            return 0.0
        if ga == 6 and gb == 6:
            return p_tb
        a_serving = ((ga + gb) % 2 == 0) == a_serves_first
        p_a_wins_game = p_a_hold if a_serving else p_a_break
        return p_a_wins_game * f(ga + 1, gb) + (1.0 - p_a_wins_game) * f(ga, gb + 1)

    return f(0, 0)


def tennis_match_prob(hold_a: float | None, hold_b: float | None, *,
                      best_of: int = 3, a_serves_first: bool = True) -> float | None:
    if best_of not in (3, 5):
        return None
    p_set = tennis_set_prob(hold_a, hold_b, a_serves_first=a_serves_first)
    if p_set is None:
        return None
    need = best_of // 2 + 1
    q = 1.0 - p_set

    @lru_cache(maxsize=None)
    def m(sa: int, sb: int) -> float:
        if sa >= need:
            return 1.0
        if sb >= need:
            return 0.0
        return p_set * m(sa + 1, sb) + q * m(sa, sb + 1)

    return m(0, 0)


def tennis_mc(hold_a, hold_b, *, best_of: int = 3, n_sims: int = 20_000,
              seed: int = 20261225) -> dict | None:
    """Estimator B (tennis): point-level MC. Serve alternates per game;
    tiebreak serving alternates per point (simplification, documented)."""
    if best_of not in (3, 5):
        return None
    if hold_a is None or hold_b is None:
        return None
    if not (0.0 <= float(hold_a) <= 1.0 and 0.0 <= float(hold_b) <= 1.0) or n_sims <= 0:
        return None
    ha, hb = float(hold_a), float(hold_b)
    rng = random.Random(seed)
    need_sets = best_of // 2 + 1

    def play_set(a_serves_first):
        ga = gb = 0
        server_a = a_serves_first
        while True:
            if ga == 6 and gb == 6:  # tiebreak
                pa = pb = 0
                serve_a = not server_a  # player due game 13 would serve... TB starts with them; approx documented
                while True:
                    p_a_point = ha if serve_a else (1.0 - hb)
                    if rng.random() < p_a_point:
                        pa += 1
                    else:
                        pb += 1
                    serve_a = not serve_a
                    if pa >= 7 and pa - pb >= 2:
                        return True
                    if pb >= 7 and pb - pa >= 2:
                        return False
            # one game
            wa = wb = 0
            p_a_point = ha if server_a else (1.0 - hb)
            while True:
                if rng.random() < p_a_point:
                    wa += 1
                else:
                    wb += 1
                if wa >= 4 and wa - wb >= 2:
                    ga += 1
                    break
                if wb >= 4 and wb - wa >= 2:
                    gb += 1
                    break
            server_a = not server_a
            if ga >= 6 and ga - gb >= 2:
                return True
            if gb >= 6 and gb - ga >= 2:
                return False

    wins = 0
    for _ in range(int(n_sims)):
        sa = sb = 0
        while sa < need_sets and sb < need_sets:
            # A serves first in set 1; alternate first server by set (approx).
            if play_set((sa + sb) % 2 == 0):
                sa += 1
            else:
                sb += 1
        if sa > sb:
            wins += 1
    return {"estimator": "B_tennis_point_mc", "n_sims": int(n_sims), "seed": seed,
            "best_of": best_of, "p_a_win_match": wins / float(n_sims)}


# --------------------------------------------------------------------------
# Combat sports (MMA, boxing): rating-logistic (A) + round-by-round MC (B)
# with finish hazards and a decision draw band.
# --------------------------------------------------------------------------


def combat_rating_prob(rating_a, rating_b, *, home_edge_elo: float = 0.0) -> float | None:
    if rating_a is None or rating_b is None:
        return None
    if not (_valid_rate(rating_a) and _valid_rate(rating_b)):
        return None
    diff = float(rating_a) - float(rating_b) + float(home_edge_elo)
    return 1.0 / (1.0 + 10.0 ** (-diff / 400.0))


def combat_mc(*, rounds: int, round_mean_a: float | None, round_sd: float | None,
              p_finish_a_per_round: float = 0.0, p_finish_b_per_round: float = 0.0,
              draw_band: float = 0.5, n_sims: int = 20_000,
              seed: int = 20261225) -> dict | None:
    """Estimator B (combat): per round, a finish lands with hazard
    p_finish_* (winner by stoppage); otherwise judges' round margin ~
    Normal(round_mean_a, round_sd) from A's perspective accumulates.
    No finish -> decision on total margin; |total| <= draw_band = draw."""
    if round_mean_a is None or round_sd is None or rounds <= 0 or n_sims <= 0:
        return None
    if not (_is_finite(round_mean_a) and _valid_rate(round_sd) and float(round_sd) > 0):
        return None
    fa, fb = float(p_finish_a_per_round), float(p_finish_b_per_round)
    if not (0.0 <= fa < 1.0 and 0.0 <= fb < 1.0 and fa + fb < 1.0):
        return None
    rng = random.Random(seed)
    aw = dr = bw = a_fin = b_fin = 0
    for _ in range(int(n_sims)):
        total = 0.0
        winner = None
        for _r in range(int(rounds)):
            u = rng.random()
            if u < fa:
                winner, a_fin = "a", a_fin + 1
                break
            if u < fa + fb:
                winner, b_fin = "b", b_fin + 1
                break
            total += rng.gauss(float(round_mean_a), float(round_sd))
        if winner is None:
            if total > float(draw_band):
                winner = "a"
            elif total < -float(draw_band):
                winner = "b"
            else:
                winner = "draw"
        if winner == "a":
            aw += 1
        elif winner == "b":
            bw += 1
        else:
            dr += 1
    n = float(n_sims)
    return {"estimator": "B_combat_round_mc", "n_sims": int(n_sims), "seed": seed,
            "rounds": int(rounds), "p_a_win": aw / n, "p_draw": dr / n,
            "p_b_win": bw / n, "p_a_win_by_finish": a_fin / n,
            "p_b_win_by_finish": b_fin / n}


# --------------------------------------------------------------------------
# Golf: field-event MC. Outright prob for a lone player is None by design.
# --------------------------------------------------------------------------


def golf_field_probs(expected_scores: dict | None, *, rounds: int = 4,
                     sigma_per_round: float = 3.0, cut_line: float | None = None,
                     top_k: int = 10, n_sims: int = 20_000,
                     seed: int = 20261225) -> dict | None:
    """P(win outright / top-k / make-cut) per player from expected totals.

    Totals ~ Normal(expected, sigma_per_round*sqrt(rounds)), independent
    across players (weather/course common shocks ignored — documented
    limitation). Ties split credit. Requires >=2 players: with one player
    there is no field to beat and the honest answer is None.
    """
    if not expected_scores or len(expected_scores) < 2:
        return None
    if rounds <= 0 or not (_valid_rate(sigma_per_round) and float(sigma_per_round) > 0):
        return None
    if not all(_is_finite(v) for v in expected_scores.values()):
        return None
    players = list(expected_scores)
    means = {p: float(expected_scores[p]) for p in players}
    sd_total = float(sigma_per_round) * math.sqrt(int(rounds))
    rng = random.Random(seed)
    win = {p: 0.0 for p in players}
    topk = {p: 0.0 for p in players}
    made = {p: 0.0 for p in players}
    for _ in range(int(n_sims)):
        scores = {p: rng.gauss(means[p], sd_total) for p in players}
        best = min(scores.values())
        n_best = sum(1 for s in scores.values() if s == best)
        for p in players:
            if scores[p] == best:
                win[p] += 1.0 / n_best
            rank_below = sum(1 for s in scores.values() if s < scores[p])
            ties = sum(1 for s in scores.values() if s == scores[p]) - 1
            rank = 1 + rank_below + 0.5 * ties
            if rank <= top_k:
                topk[p] += 1.0
            if cut_line is not None and scores[p] <= float(cut_line):
                made[p] += 1.0
    n = float(n_sims)
    return {"estimator": "B_golf_field_mc", "n_sims": int(n_sims), "seed": seed,
            "n_players": len(players),
            "p_win": {p: round(win[p] / n, 5) for p in players},
            "p_topk": {p: round(topk[p] / n, 5) for p in players},
            "top_k": int(top_k),
            "p_make_cut": ({p: round(made[p] / n, 5) for p in players}
                           if cut_line is not None else None)}


# --------------------------------------------------------------------------
# Dispatcher: one call per matchup -> {a, b, disagreement, ...} with None
# estimators wherever inputs are missing. Never invents a probability.
# --------------------------------------------------------------------------


def estimate(sport: str, **inputs) -> dict:
    spec = SPORT_REGISTRY.get(sport)
    if spec is None:
        return {"sport": sport, "estimator_a": None, "estimator_b": None,
                "disagreement": None, "error": f"unknown sport {sport!r}"}
    n_sims = int(inputs.get("n_sims") or 20_000)
    seed = int(inputs.get("seed") or 20261225)
    a = b = None
    extra: dict = {}
    if spec.structure in ("two_way_ot", "three_way_draw"):
        lam = goal_lambdas(inputs.get("home_gf"), inputs.get("home_ga"),
                           inputs.get("away_gf"), inputs.get("away_ga"),
                           home_goal_factor=inputs.get("home_goal_factor", spec.home_goal_factor),
                           league_mean=inputs.get("league_mean"))
        if lam is not None:
            probs = poisson_match_probs(lam[0], lam[1], rho=spec.dixon_coles_rho)
            final = regulation_to_final(probs) if spec.structure == "two_way_ot" else probs
            a = final
            b_mc = goals_mc(lam[0], lam[1], n_sims=n_sims, seed=seed)
            if b_mc is not None and spec.structure == "two_way_ot":
                b_mc = {**b_mc, **(regulation_to_final(b_mc) or {})}
            b = b_mc
            extra = {"lambda_home": lam[0], "lambda_away": lam[1]}
    elif spec.key == "Tennis":
        p_a = tennis_match_prob(inputs.get("hold_a"), inputs.get("hold_b"),
                                best_of=int(inputs.get("best_of") or 3))
        a = {"p_a_win_match": p_a} if p_a is not None else None
        b = tennis_mc(inputs.get("hold_a"), inputs.get("hold_b"),
                      best_of=int(inputs.get("best_of") or 3), n_sims=n_sims, seed=seed)
    elif spec.key == "Cricket":
        fmt = str(inputs.get("fmt") or "T20")
        margin = cricket_expected_margin(inputs.get("home_runs_for"), inputs.get("home_runs_against"),
                                         inputs.get("away_runs_for"), inputs.get("away_runs_against"),
                                         fmt=fmt)
        cfgf = CRICKET_FORMATS.get(fmt.upper())
        if margin is not None and cfgf is not None:
            a = {"p_home_win": margin_prob(margin, cfgf["margin_sd"]),
                 "expected_margin_runs": margin}
        eh = inputs.get("expected_home_total")
        ea = inputs.get("expected_away_total")
        if eh is None and cfgf is not None and inputs.get("home_runs_for") is not None:
            eh = (float(inputs["home_runs_for"]) + float(inputs["away_runs_against"])) / 2.0 + cfgf["home_edge_runs"] / 2.0
            ea = (float(inputs["away_runs_for"]) + float(inputs["home_runs_against"])) / 2.0 - cfgf["home_edge_runs"] / 2.0
        b = cricket_innings_mc(eh, ea, fmt=fmt, n_sims=n_sims, seed=seed)
    elif spec.key == "Rugby":
        variant = str(inputs.get("variant") or "union")
        cfgv = RUGBY_VARIANTS.get(variant.lower())
        margin = rugby_expected_margin(inputs.get("home_pf"), inputs.get("home_pa"),
                                       inputs.get("away_pf"), inputs.get("away_pa"),
                                       variant=variant,
                                       home_edge_points=inputs.get("home_edge_points"))
        if margin is not None and cfgv is not None:
            p_h = margin_prob(margin, cfgv["margin_sd"])
            a = {"p_home_win": p_h, "expected_margin_points": margin}
        b = rugby_mc(inputs.get("home_tries_lambda"), inputs.get("away_tries_lambda"),
                     variant=variant, conv_p=float(inputs.get("conv_p") or 0.72),
                     home_pens_lambda=float(inputs.get("home_pens_lambda") or 2.0),
                     away_pens_lambda=float(inputs.get("away_pens_lambda") or 2.0),
                     n_sims=n_sims, seed=seed)
    elif spec.structure == "bout":
        rounds = int(inputs.get("rounds") or (5 if spec.key == "MMA" else 12))
        p_a = combat_rating_prob(inputs.get("rating_a"), inputs.get("rating_b"),
                                 home_edge_elo=float(inputs.get("home_edge_elo") or 0.0))
        a = {"p_a_win": p_a} if p_a is not None else None
        b = combat_mc(rounds=rounds, round_mean_a=inputs.get("round_mean_a"),
                      round_sd=inputs.get("round_sd"),
                      p_finish_a_per_round=float(inputs.get("p_finish_a_per_round") or 0.0),
                      p_finish_b_per_round=float(inputs.get("p_finish_b_per_round") or 0.0),
                      draw_band=float(inputs.get("draw_band") if inputs.get("draw_band") is not None else 0.5),
                      n_sims=n_sims, seed=seed)
    elif spec.key == "Golf":
        b = golf_field_probs(inputs.get("expected_scores"),
                             rounds=int(inputs.get("rounds") or 4),
                             sigma_per_round=float(inputs.get("sigma_per_round") or 3.0),
                             cut_line=inputs.get("cut_line"),
                             top_k=int(inputs.get("top_k") or 10),
                             n_sims=n_sims, seed=seed)
        extra = {"note": "no lone-player Estimator A exists for a field event; "
                         "outright prob requires the supplied field distribution"}
    dis = None
    if a is not None and b is not None:
        pa = a.get("p_home_win", a.get("p_a_win", a.get("p_a_win_match")))
        pb = b.get("p_home_win", b.get("p_a_win", b.get("p_a_win_match")))
        dis = disagreement(pa, pb)
    return {"sport": sport, "enablement": ENABLEMENT, "estimator_a": a,
            "estimator_b": b, "disagreement": dis, **extra}


# --------------------------------------------------------------------------
# Trades <-> positions: payoff-vector classification over an event's legs.
# Complement to position_guard_b682dfa8 (binary-pair guard wired into the
# pipeline): this handles 3-way soccer events and reports, never acts.
# A finding is a REVIEW item for a human — this code emits no hedge orders.
# --------------------------------------------------------------------------


def _leg_of(ticker: str) -> str:
    return str(ticker or "").rsplit("-", 1)[-1].upper()


def _event_key(ticker: str) -> str:
    return str(ticker or "").rsplit("-", 1)[0]


def payoff_vector(trade: dict, outcomes: list[str]) -> dict[str, float]:
    """Contracts paid per outcome: YES leg pays iff that leg wins;
    NO leg pays iff it does not. `contracts` scales the vector."""
    leg = _leg_of(trade.get("ticker", ""))
    n = float(trade.get("contracts") or 0)
    side = str(trade.get("side") or "yes").lower()
    out = {}
    for o in outcomes:
        wins = (o == leg)
        out[o] = n * (1.0 if (wins if side == "yes" else not wins) else 0.0)
    return out


def classify_event_positions(trades: list[dict],
                               event_universe: dict[str, list[str]] | None = None) -> list[dict]:
    """Flag duplicate-direction stacking and offsetting (hedge-like)
    exposure within each event. Pure over trade dicts; read-only.

    `event_universe` maps event key -> full outcome-leg list from the
    markets table (including legs nobody holds, e.g. soccer TIE or the
    opponent leg of a same-ticker hedge). Without it, held legs are the
    universe (+__OTHER__ when >2 legs or a draw leg is held) — correct for
    binary pairs, conservative elsewhere; db_position_snapshot passes the
    stored universe.
    """
    by_event: dict[str, list[dict]] = {}
    for t in trades:
        by_event.setdefault(_event_key(t.get("ticker", "")), []).append(t)
    findings: list[dict] = []
    for event, ts in sorted(by_event.items()):
        if len(ts) < 2:
            continue
        if event_universe and event in event_universe:
            outcomes = list(event_universe[event])
        else:
            legs = sorted({_leg_of(t.get("ticker", "")) for t in ts})
            outcomes = list(legs)
            if len(legs) > 2 or (set(legs) & DRAW_LEGS):
                outcomes.append("__OTHER__")
        vecs = {t["id"]: payoff_vector(t, outcomes) for t in ts if t.get("id") is not None}
        ids = list(vecs)
        for i in range(len(ids)):
            for j in range(i + 1, len(ids)):
                v1, v2 = vecs[ids[i]], vecs[ids[j]]
                s1 = {o for o, v in v1.items() if v > 0}
                s2 = {o for o, v in v2.items() if v > 0}
                if not s1 or not s2:
                    continue
                if s1 == s2:
                    kind = "DUPLICATE_DIRECTIONAL_REVIEW"
                elif s1.isdisjoint(s2) and (s1 | s2) == set(outcomes):
                    kind = "HEDGE_EXACT_REVIEW"  # pays iff the other doesn't: pure offset
                elif s1.isdisjoint(s2):
                    kind = "SPLIT_EXPOSURE_REVIEW"  # both lose on remaining outcomes (e.g. draw)
                else:
                    kind = "CORRELATED_REVIEW"  # overlapping but non-identical payoff sets
                findings.append({"event_ticker": event, "kind": kind,
                                 "trade_ids": [ids[i], ids[j]],
                                 "paying_outcomes": {str(ids[i]): sorted(s1), str(ids[j]): sorted(s2)},
                                 "action": "REVIEW_ONLY_NO_AUTOMATIC_HEDGE"})
    return findings


def position_audit(trades: list[dict],
                   event_universe: dict[str, list[str]] | None = None) -> dict:
    """Correlate open trades to positions: orphans (missing signal/order
    correlation when those fields are present in the rows) + event-level
    duplicate/hedge findings. Statuses outside OPEN_TRADE_STATUSES are
    ignored for exposure (they are not correlating positions)."""
    open_trades = [t for t in trades
                   if "status" not in t or t.get("status") in OPEN_TRADE_STATUSES]
    orphans = []
    for t in open_trades:
        missing = [f for f in ("signal_id", "kalshi_order_id")
                   if f in t and not t.get(f)]
        if missing:
            orphans.append({"trade_id": t.get("id"), "ticker": t.get("ticker"),
                            "missing_correlation": missing})
    return {"open_trades": len(open_trades), "orphans": orphans,
            "findings": classify_event_positions(open_trades, event_universe),
            "hedge_orders_emitted": 0}


# --------------------------------------------------------------------------
# Read-only DB coverage audit (mode=ro via db.connect_readonly in main;
# every query here is a SELECT and safe-guard returns 'n/a' on odd schemas).
# --------------------------------------------------------------------------


def _safe_count(conn, sql: str, params=()) -> int | str:
    try:
        row = conn.execute(sql, params).fetchone()
        return int(row[0]) if row and row[0] is not None else 0
    except Exception:
        return "n/a"


def coverage_audit(conn) -> dict:
    """Per-sport stored-evidence counts. Never writes. Categories/series
    come from the registry; games/team_stats by registry league labels."""
    out: dict[str, dict] = {}
    for spec in SPORT_REGISTRY.values():
        live_sql = ("SELECT COUNT(*) FROM markets WHERE category=? AND yes_bid>0 "
                    "AND yes_ask>yes_bid AND yes_ask<1")
        series_n = "n/a"
        if spec.evidenced_game_series:
            ph = ",".join("?" * len(spec.evidenced_game_series))
            series_n = _safe_count(conn, f"SELECT COUNT(*) FROM markets WHERE series_ticker IN ({ph})",
                                   tuple(spec.evidenced_game_series))
        league_ph = ",".join("?" * len(spec.league_labels))
        games_n = _safe_count(conn, f"SELECT COUNT(*) FROM games WHERE league IN ({league_ph})",
                              spec.league_labels)
        stats_n = _safe_count(conn, f"SELECT COUNT(*) FROM team_stats WHERE league IN ({league_ph})",
                              spec.league_labels)
        markets_n = _safe_count(conn, "SELECT COUNT(*) FROM markets WHERE category=?", (spec.category,))
        status = ("NO_EVIDENCED_MARKETS" if markets_n == 0 and series_n in (0, "n/a")
                  else "MARKETS_ONLY_NO_MODEL_INPUTS" if games_n == 0
                  else "HAS_MODEL_INPUTS")
        out[spec.key] = {
            "category": spec.category,
            "markets_by_category": markets_n,
            "two_sided_live": _safe_count(conn, live_sql, (spec.category,)),
            "game_series_markets": series_n,
            "resolutions": _safe_count(conn, "SELECT COUNT(*) FROM market_resolutions WHERE category=?",
                                       (spec.category,)),
            "games": games_n, "team_stats": stats_n,
            "signals": _safe_count(conn, "SELECT COUNT(*) FROM signals s JOIN markets m "
                                         "ON m.ticker=s.ticker WHERE m.category=?", (spec.category,)),
            "trades": _safe_count(conn, "SELECT COUNT(*) FROM trades WHERE category=?", (spec.category,)),
            "structure": spec.structure, "enablement": ENABLEMENT, "status": status,
        }
    return out


def db_position_snapshot(conn) -> dict:
    """Open-trade correlation snapshot from the DB (SELECTs only): counts by
    signal decision + the payoff classifier over open trades."""
    try:
        rows = [dict(r) for r in conn.execute(
            "SELECT t.id, t.ticker, t.side, t.contracts, t.units, t.status, "
            "t.signal_id, t.kalshi_order_id, t.category, s.decision AS signal_decision "
            "FROM trades t LEFT JOIN signals s ON s.id=t.signal_id").fetchall()]
    except Exception:
        return {"error": "trades/signals tables unavailable"}
    open_rows = [r for r in rows if r.get("status") in OPEN_TRADE_STATUSES]
    # Full leg universe per event from stored markets (incl. unheld legs such
    # as soccer TIE) so payoff classification is exact, not held-legs-only.
    universe: dict[str, list[str]] = {}
    try:
        legs_by_event: dict[str, set] = {}
        for r in conn.execute("SELECT ticker, event_ticker FROM markets").fetchall():
            ev = r["event_ticker"] or _event_key(r["ticker"])
            legs_by_event.setdefault(ev, set()).add(_leg_of(r["ticker"]))
        universe = {e: sorted(ls) for e, ls in legs_by_event.items()}
    except Exception:
        universe = {}
    by_decision: dict[str, int] = {}
    for r in open_rows:
        k = r.get("signal_decision") or "NO_SIGNAL_ROW"
        by_decision[k] = by_decision.get(k, 0) + 1
    audit = position_audit(open_rows, universe)
    by_category: dict[str, int] = {}
    for r in open_rows:
        k = r.get("category") or "?"
        by_category[k] = by_category.get(k, 0) + 1
    return {"trades_total": len(rows), "open_trades": len(open_rows),
            "open_by_signal_decision": by_decision,
            "open_by_category": by_category,
            "orphans": audit["orphans"], "findings": audit["findings"],
            "hedge_orders_emitted": 0,
            "note": "REVIEW_ONLY: findings are for a human/integrator; no "
                    "order is placed, cancelled, or hedged by this module. "
                    "Order-path enforcement: position_guard_b682dfa8 (#377)."}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Expanded-sports coverage + position audit (read-only)")
    ap.add_argument("--db", default="data/savehumanity.db")
    args = ap.parse_args(argv)
    from .db import connect_readonly
    conn = connect_readonly(Path(args.db))
    try:
        report = {
            "session": "arena/3ab8efc1-savehumanity",
            "mode": "read_only_no_orders_no_hedges",
            "registry": {k: decorate_registry(v) for k, v in SPORT_REGISTRY.items()},
            "coverage": coverage_audit(conn),
            "positions": db_position_snapshot(conn),
        }
    finally:
        conn.close()
    print(json.dumps(report, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

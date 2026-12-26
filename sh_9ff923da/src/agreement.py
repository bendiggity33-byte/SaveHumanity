"""ESPN-vs-independent-source agreement analyzer (issue #97 follow-up).

Compares two lists of canonical Game records (primary = ESPN, independent =
Basketball-Reference) and produces measured agreement statistics:

  * coverage: games matched by (date, away, home); games only in one source
  * finals agreement: per-team final scores (2 per game)
  * winner agreement: game winner derived from finals
  * quarter-level agreement: only where BOTH sources recorded quarter lines
  * internal integrity: sum(quarter lines) == final, per source, per team

The output feeds the pre-registered Tier-B policy decision pack. It measures
OBSERVABLE agreement between two secondary sources; it does not by itself
establish that either source matches the official league record (see the
report's Limitations section).
"""

from typing import Dict, List, Optional

from canonical import Game


def _index(games: List[Game]) -> Dict[tuple, Game]:
    out = {}
    for g in games:
        key = g.key()
        if key in out:
            raise ValueError("duplicate game key in input: %r" % (key,))
        out[key] = g
    return out


def compare_sources(primary: List[Game], independent: List[Game],
                    primary_label: str = "espn",
                    independent_label: str = "br") -> dict:
    a = _index(primary)
    b = _index(independent)
    matched = sorted(set(a) & set(b))
    only_a = sorted(set(a) - set(b))
    only_b = sorted(set(b) - set(a))

    finals_compared = 0
    finals_mismatches = []
    winner_compared = 0
    winner_mismatches = []
    quarters_compared = 0
    quarter_mismatches = []

    for key in matched:
        ga, gb = a[key], b[key]
        for side in ("away", "home"):
            pa = getattr(ga, "%s_pts" % side)
            pb = getattr(gb, "%s_pts" % side)
            finals_compared += 1
            if pa != pb:
                finals_mismatches.append({
                    "game": list(key), "side": side,
                    "%s_pts" % primary_label: pa,
                    "%s_pts" % independent_label: pb,
                })
        winner_compared += 1
        if ga.winner() != gb.winner():
            winner_mismatches.append({
                "game": list(key),
                "winner_%s" % primary_label: ga.winner(),
                "winner_%s" % independent_label: gb.winner(),
            })
        qa = [ga.away_quarters, ga.home_quarters]
        qb = [gb.away_quarters, gb.home_quarters]
        if all(q is not None for q in qa) and all(q is not None for q in qb):
            for side, aq, bq in zip(("away", "home"), qa, qb):
                if len(aq) == len(bq):
                    for idx, (x, y) in enumerate(zip(aq, bq)):
                        quarters_compared += 1
                        if x != y:
                            quarter_mismatches.append({
                                "game": list(key), "side": side,
                                "period": idx + 1,
                                "%s" % primary_label: x,
                                "%s" % independent_label: y,
                            })
                else:
                    quarter_mismatches.append({
                        "game": list(key), "side": side,
                        "issue": "period_count_differs",
                        "%s" % primary_label: aq,
                        "%s" % independent_label: bq,
                    })

    def integrity(games: List[Game]) -> dict:
        checked = 0
        failures = []
        for g in games:
            ok = g.quarter_sum_ok()
            if ok is None:
                continue
            checked += 1
            if not ok:
                failures.append(g.to_dict())
        return {"checked": checked, "failures": failures}

    return {
        "primary_label": primary_label,
        "independent_label": independent_label,
        "games_%s" % primary_label: len(a),
        "games_%s" % independent_label: len(b),
        "games_matched": len(matched),
        "games_only_in_%s" % primary_label: [list(k) for k in only_a],
        "games_only_in_%s" % independent_label: [list(k) for k in only_b],
        "finals_compared": finals_compared,
        "finals_mismatches": finals_mismatches,
        "finals_agreement_rate": (
            (finals_compared - len(finals_mismatches)) / finals_compared
            if finals_compared else None),
        "winner_compared": winner_compared,
        "winner_mismatches": winner_mismatches,
        "winner_agreement_rate": (
            (winner_compared - len(winner_mismatches)) / winner_compared
            if winner_compared else None),
        "quarters_compared": quarters_compared,
        "quarter_mismatches": quarter_mismatches,
        "quarter_agreement_rate": (
            (quarters_compared - len([m for m in quarter_mismatches
                                      if "period" in m])) / quarters_compared
            if quarters_compared else None),
        "internal_integrity_%s" % primary_label: integrity(primary),
        "internal_integrity_%s" % independent_label: integrity(independent),
    }


def games_from_corpus_json(payload: dict, source_label: str) -> List[Game]:
    """Load the fixture corpus JSON files into Game records."""
    games = []
    for rec in payload.get("games", []):
        if "date" not in rec or "away" not in rec or "home" not in rec:
            raise ValueError("corpus record missing fields: %r" % rec)
        g = Game(
            date=rec["date"], away=rec["away"], away_pts=int(rec["away_pts"]),
            home=rec["home"], home_pts=int(rec["home_pts"]),
            status=rec.get("note") == "OT" and "Final/OT" or rec.get("status", "Final"),
            away_quarters=rec.get("away_quarters"),
            home_quarters=rec.get("home_quarters"),
            source=source_label,
        )
        games.append(g)
    return games

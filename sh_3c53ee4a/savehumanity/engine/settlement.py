"""Settlement: sealed ledger picks settle ONLY from verified official
finals (play league results feed) — never from Kalshi's own result field
alone when an official sports final is the ground truth. The settlement
stamp is stamped into the ledger and surfaced on the dashboard."""
from __future__ import annotations

from ..timeutil import now_iso


def outcome_from_final(final_home_score: int, final_away_score: int, picked_team_is_home: bool) -> str:
    """'yes' if the picked side won the verified final."""
    picked_won = (final_home_score > final_away_score) if picked_team_is_home else (final_away_score > final_home_score)
    return "yes" if picked_won else "no"


def settle_sealed_picks(ledger, store) -> list[dict]:
    """Walk sealed_pick records; settle those whose game has a VERIFIED
    final in the store. Idempotent: already-settled picks are skipped."""
    settled_keys = {r["payload"].get("pick_sha256") for r in ledger.records("settlement")}
    out = []
    for rec in ledger.records("sealed_pick"):
        p = rec["payload"]
        key = p.get("pick_sha256")
        if key in settled_keys:
            continue
        game_id = p.get("game_id")
        if not game_id:
            continue
        final = store.result(game_id)
        if not final or not final.get("verified"):
            continue  # refuse to settle on unverified scores
        picked_home = p.get("picked_team") == final["home_team"]
        if p.get("picked_team") not in (final["home_team"], final["away_team"]):
            continue
        outcome = outcome_from_final(final["home_score"], final["away_score"], picked_home)
        check = ledger.verify_pick_against_settlement(p, {"outcome": outcome})
        stamp = now_iso()
        srec = ledger.append("settlement", {
            "pick_sha256": key, "game_id": game_id, "official_outcome_for_picked_team": outcome,
            "pick_won": check["pick_won"], "hash_ok": check["hash_ok"],
            "sealed_before_tip": check["sealed_before_tip"],
            "final_home": final["home_score"], "final_away": final["away_score"],
            "settlement_stamp": stamp,
            "source": "official finals feed (verified row)",
        })
        out.append({"pick_sha256": key, "won": check["pick_won"], "settlement_stamp": stamp,
                    "record_hash": srec["record_hash"]})
    return out

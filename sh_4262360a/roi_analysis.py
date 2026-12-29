"""Reproducible, evidence-separated ROI reports for frozen research artifacts.

This module is intentionally offline and read-only.  It recomputes trade metrics
from result JSON instead of trusting a report's cached totals, keeps synthetic
fixtures separate from archived DEMO paper records, and leaves ROI unranked when
there is no eligible settled sample.  It never fetches data or places orders.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import statistics
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

from .research_metrics import gate_summary, probability_metrics, trade_summary

SCHEMA_VERSION = 1
REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUTS = (
    REPO_ROOT / "research/arena-demo-replay",
    REPO_ROOT / "research/arena-4262360a/generated",
)
DEFAULT_OUTPUT = REPO_ROOT / "research/arena-demo-replay/roi"
DEFAULT_GATE_ABLATION = REPO_ROOT / "research/arena-4650fc18-gate-ablation/gate_ablation_result__sh-9fd297b77109ba09212b095c.json"
RESEARCH_REFERENCE_DATE = "2026-12-28"
MARKET_EVIDENCE_CLASSES = {"kalshi_demo_archive", "official_verified", "paper"}
SYNTHETIC_EVIDENCE_CLASS = "synthetic_fixture"
VERIFIED_DEMO_EVIDENCE_CLASS = "verified_demo"
EVIDENCE_LABELS = {
    "kalshi_demo_archive": "Archived DEMO quotes + official-final paper settlement",
    "official_verified": "Official-verified paper records",
    "paper": "Paper records (settlement evidence required)",
    SYNTHETIC_EVIDENCE_CLASS: "Synthetic fixture / paper mechanism test",
    VERIFIED_DEMO_EVIDENCE_CLASS: "Verified DEMO fills",
    "unknown": "Unknown evidence class",
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sha256_json(value: Any) -> str:
    return hashlib.sha256(json.dumps(
        value, sort_keys=True, separators=(",", ":"), default=str
    ).encode("utf-8")).hexdigest()


def _number(value: Any) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def _relative(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(REPO_ROOT))
    except ValueError:
        return str(path)


GENESIS_HASH = "0" * 64
SYNTHETIC_SETTLEMENT_SOURCE = "SYNTHETIC_FIXTURE_NOT_OFFICIAL"
ARCHIVE_SETTLEMENT_SOURCE = "OFFICIAL_FINAL_PAPER_SETTLEMENT_DEMO_ARCHIVE_ENTRY"
OFFICIAL_SETTLEMENT_SOURCE = "OFFICIAL_INPUT_PAPER_SETTLEMENT"
OFFICIAL_EVIDENCE_CLASS = "official_verified"


def record_evidence_class(record: dict[str, Any]) -> str:
    """Use explicit evidence labels; never infer evidence from a ticker."""
    if record.get("verified_demo_trade") is True:
        return VERIFIED_DEMO_EVIDENCE_CLASS
    conditions = record.get("market_conditions") or {}
    return str(
        conditions.get("evidence_class") or record.get("evidence_class")
        or record.get("paper_record_class") or "unknown"
    )


def _verified_demo_fill(record: dict[str, Any]) -> bool:
    conditions = record.get("market_conditions") or {}
    return bool(
        record.get("verified_demo_trade") is True
        and (record.get("verified_demo_fill") is True
             or conditions.get("verified_demo_fill") is True)
        and record.get("execution_class") in {"verified_demo", "demo_fill", "settled_demo"}
    )


def _canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), default=str)


def _timestamp(value: Any) -> float | None:
    if value is None or value == "" or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value) if math.isfinite(float(value)) else None
    text = str(value).strip()
    try:
        number = float(text)
        return number if math.isfinite(number) else None
    except ValueError:
        pass
    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return parsed.timestamp()
    except ValueError:
        return None


def verify_ledger(entries: Iterable[dict[str, Any]] | None) -> dict[str, Any]:
    """Independently verify the hash chain instead of trusting cached status."""
    if entries is None:
        return {"ok": False, "entries": 0, "first_bad_seq": None,
                "reason": "ledger_entries_missing"}
    previous = GENESIS_HASH
    count = 0
    for entry in entries:
        count += 1
        try:
            seq = int(entry.get("seq"))
            ts = float(entry["ts"])
            kind = str(entry["kind"])
            payload = entry["payload"]
            payload_json = entry["payload_json"]
            if (not math.isfinite(ts) or seq != count
                    or payload_json != _canonical_json(payload)
                    or entry.get("prev_hash") != previous):
                return {"ok": False, "entries": count, "first_bad_seq": seq,
                        "reason": "ledger_payload_or_link_mismatch"}
            expected = hashlib.sha256(
                f"{previous}|{ts:.6f}|{kind}|{payload_json}".encode("utf-8")
            ).hexdigest()
            if entry.get("entry_hash") != expected:
                return {"ok": False, "entries": count, "first_bad_seq": seq,
                        "reason": "ledger_hash_mismatch"}
            previous = expected
        except (KeyError, TypeError, ValueError, OverflowError):
            return {"ok": False, "entries": count, "first_bad_seq": count,
                    "reason": "malformed_ledger_entry"}
    return {"ok": True, "entries": count, "first_bad_seq": None, "reason": None}


def _matching_settlement(record: dict[str, Any], entries: list[dict[str, Any]]) -> dict[str, Any] | None:
    pick_hash = record.get("pick_sha256")
    game_id = str(record.get("game_id") or "")
    matches = []
    for entry in entries:
        if not isinstance(entry, dict) or entry.get("kind") != "settlement":
            continue
        payload = entry.get("payload")
        if not isinstance(payload, dict):
            continue
        if pick_hash and payload.get("pick_sha256") != pick_hash:
            continue
        if not pick_hash and payload.get("game_id") != game_id:
            continue
        if game_id and payload.get("game_id") not in (None, game_id):
            continue
        matches.append(payload)
    if len(matches) != 1:
        return None
    payload = matches[0]
    if payload.get("outcome") != record.get("outcome"):
        return None
    ledger_pnl = _number(payload.get("pnl_usd"))
    record_pnl = _number(record.get("pnl_usd"))
    if ledger_pnl is None or record_pnl is None or not math.isclose(
            ledger_pnl, record_pnl, rel_tol=1e-9, abs_tol=1e-9):
        return None
    return payload


def _chronology(record: dict[str, Any], evidence: str) -> tuple[bool, str]:
    evaluated = _timestamp(record.get("published_at") or record.get("evaluated_at"))
    tip = _timestamp(record.get("event_start") or record.get("tip_time"))
    final = _timestamp(record.get("final_at"))
    available_value = record.get("result_available_at")
    available = _timestamp(available_value)
    if None in (evaluated, tip, final):
        return False, "missing_entry_tip_or_final_timestamp"
    if not (evaluated < tip and final >= tip and final > evaluated):
        return False, "invalid_entry_final_chronology"
    if evidence == SYNTHETIC_EVIDENCE_CLASS and available_value in (None, ""):
        # Old synthetic fixtures did not persist result_available_at.  Their
        # explicit synthetic settlement source is required below; this fallback
        # is never permitted for official or verified-demo outcomes.
        available = final
        basis = "synthetic_final_at_fallback"
    else:
        basis = "explicit_result_availability"
    if available is None or not (available > tip and available >= final):
        return False, "invalid_or_missing_result_availability"
    if record.get("published_before_tip") is False:
        return False, "pick_not_marked_published_before_tip"
    return True, basis


def _explicit_official_proof(record: dict[str, Any]) -> bool:
    conditions = record.get("market_conditions") or {}
    verified = (record.get("verified_official") is True
                or record.get("settlement_verified_official") is True)
    source = (conditions.get("settlement_source_url") or record.get("settlement_source_url"))
    payload_hash = (conditions.get("settlement_payload_sha256")
                    or record.get("settlement_payload_sha256"))
    return bool(verified and source and payload_hash)


def settlement_eligibility(
    record: dict[str, Any], ledger_entries: Iterable[dict[str, Any]] | None = None,
) -> tuple[bool, str]:
    """Explain whether one candidate may contribute to settled ROI.

    A ledger, when supplied, must verify and contain exactly one matching
    settlement for the pick.  Without a ledger, only an explicitly labelled
    legacy synthetic paper settlement can be admitted; official and demo
    outcomes fail closed.  This is deliberately conservative for ROI.
    """
    if record.get("decision") != "BET":
        return False, "not_a_bet"
    if record.get("outcome") not in {"win", "loss"}:
        return False, "no_settled_win_loss_outcome"
    if record.get("settled") is not True:
        return False, "settled_flag_not_true"
    pnl, stake = _number(record.get("pnl_usd")), _number(record.get("stake_usd"))
    if pnl is None or stake is None or stake <= 0:
        return False, "invalid_pnl_or_nonpositive_stake"
    evidence = record_evidence_class(record)
    conditions = record.get("market_conditions") or {}
    if evidence == SYNTHETIC_EVIDENCE_CLASS:
        if record.get("execution_class") not in {"paper_synthetic", "paper"}:
            return False, "synthetic_row_not_paper_execution"
        if record.get("verified_demo_trade") is True:
            return False, "synthetic_row_claims_demo_fill"
    elif evidence == VERIFIED_DEMO_EVIDENCE_CLASS:
        if not _verified_demo_fill(record):
            return False, "missing_verified_demo_fill_evidence"
        if conditions.get("settlement_evidence_class") != OFFICIAL_EVIDENCE_CLASS:
            return False, "demo_settlement_not_official_verified"
    elif evidence in MARKET_EVIDENCE_CLASSES:
        if conditions.get("settlement_evidence_class") != OFFICIAL_EVIDENCE_CLASS:
            return False, "paper_settlement_not_official_verified"
    else:
        return False, "unknown_evidence_class"
    chronology_ok, chronology_reason = _chronology(record, evidence)
    if not chronology_ok:
        return False, chronology_reason

    entries = list(ledger_entries) if ledger_entries is not None else None
    if entries is not None and entries:
        verification = verify_ledger(entries)
        if not verification["ok"]:
            return False, "ledger_verification_failed:" + str(verification["reason"])
        settlement = _matching_settlement(record, entries)
        if settlement is None:
            return False, "matching_settlement_ledger_entry_missing_or_mismatched"
        source = str(settlement.get("source") or "")
        if evidence == SYNTHETIC_EVIDENCE_CLASS:
            if source != SYNTHETIC_SETTLEMENT_SOURCE or settlement.get("verified_official") is not False:
                return False, "synthetic_ledger_settlement_not_explicitly_non_official"
        elif evidence == VERIFIED_DEMO_EVIDENCE_CLASS:
            if (settlement.get("verified_official") is not True
                    or "SYNTHETIC" in source.upper()):
                return False, "demo_ledger_settlement_not_verified"
        elif source not in {ARCHIVE_SETTLEMENT_SOURCE, OFFICIAL_SETTLEMENT_SOURCE}:
            return False, "official_ledger_settlement_source_not_accepted"
        elif settlement.get("verified_official") is not True:
            return False, "official_ledger_settlement_not_verified"
        return True, "verified_ledger_settlement"

    # Legacy synthetic result files have an explicit settlement source and
    # pick hash but no chain.  Keep them usable only as mechanism tests.
    if evidence == SYNTHETIC_EVIDENCE_CLASS:
        if (record.get("settlement_source") == SYNTHETIC_SETTLEMENT_SOURCE
                and record.get("pick_sha256")
                and record.get("published_before_tip") is True):
            return True, "legacy_explicit_synthetic_settlement_no_ledger"
        return False, "synthetic_settlement_proof_missing"
    if evidence in MARKET_EVIDENCE_CLASSES and _explicit_official_proof(record):
        return True, "explicit_official_settlement_proof_no_ledger"
    if evidence == VERIFIED_DEMO_EVIDENCE_CLASS and _explicit_official_proof(record):
        return True, "explicit_verified_demo_settlement_proof_no_ledger"
    return False, "settlement_proof_missing_without_ledger"


def eligible_settled_records(
    records: Iterable[dict[str, Any]], ledger_entries: Iterable[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Return only candidates passing all settlement and numeric checks."""
    entries = list(ledger_entries) if ledger_entries is not None else None
    return [record for record in records
            if settlement_eligibility(record, entries)[0]]


def settlement_exclusions(
    records: Iterable[dict[str, Any]], ledger_entries: Iterable[dict[str, Any]] | None = None,
) -> dict[str, int]:
    entries = list(ledger_entries) if ledger_entries is not None else None
    counts: Counter[str] = Counter()
    for record in records:
        if record.get("decision") == "BET" and record.get("outcome") in {"win", "loss"}:
            eligible, reason = settlement_eligibility(record, entries)
            if not eligible:
                counts[reason] += 1
    return dict(sorted(counts.items()))


def _chronological(records: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    def key(row: dict[str, Any]) -> tuple[float, str]:
        value = row.get("evaluation_id")
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            return float(value), str(row.get("game_id") or "")
        return float("inf"), str(row.get("evaluation_id") or row.get("game_id") or "")
    return sorted(records, key=key)


def _return_diagnostics(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Realized return and pre-trade EV uncertainty, without overstating significance."""
    returns = []
    evs = []
    for row in records:
        stake = _number(row.get("stake_usd"))
        pnl = _number(row.get("pnl_usd"))
        if stake is not None and stake > 0 and pnl is not None:
            returns.append(pnl / stake)
        ev = _number(row.get("ev_per_contract"))
        if ev is not None:
            evs.append(ev)

    def summarize(values: list[float]) -> dict[str, Any]:
        if not values:
            return {"n": 0, "mean": None, "std": None, "stderr": None,
                    "ci95": [None, None], "t_stat": None}
        mean = statistics.fmean(values)
        if len(values) < 2:
            return {"n": len(values), "mean": mean, "std": None, "stderr": None,
                    "ci95": [None, None], "t_stat": None}
        std = statistics.stdev(values)
        stderr = std / math.sqrt(len(values))
        if stderr == 0:
            return {"n": len(values), "mean": mean, "std": std, "stderr": 0.0,
                    "ci95": [mean, mean], "t_stat": None}
        return {
            "n": len(values), "mean": mean, "std": std, "stderr": stderr,
            "ci95": [mean - 1.96 * stderr, mean + 1.96 * stderr],
            "t_stat": mean / stderr,
        }

    realized = summarize(returns)
    expected = summarize(evs)
    return {
        "realized_return_per_stake": realized,
        "pre_trade_ev_per_contract": expected,
        "significance_basis": "normal-approximation diagnostic; small samples are not proof of significance",
        "positive_realized_return_ci95": bool(
            realized["ci95"][0] is not None and realized["ci95"][0] > 0
        ),
        "positive_ev_ci95": bool(
            expected["ci95"][0] is not None and expected["ci95"][0] > 0
        ),
    }


def _grouped(
    records: list[dict[str, Any]], field: str,
    ledger_entries: Iterable[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    groups: dict[str, list[dict[str, Any]]] = {}
    for record in records:
        conditions = record.get("market_conditions") or {}
        if field == "category":
            value = (record.get("category") or record.get("sport_category")
                     or conditions.get("category") or conditions.get("market_category"))
        elif field == "market_type":
            value = (record.get("market_type") or conditions.get("market_type")
                     or conditions.get("market_type_label"))
        else:
            value = record
            for part in field.split("."):
                value = value.get(part) if isinstance(value, dict) else None
        groups.setdefault(str(value or "not_supplied"), []).append(record)
    output = []
    for name, rows in groups.items():
        settled = eligible_settled_records(rows, ledger_entries)
        metrics = trade_summary(settled)
        metrics.update({
            field: name, "evaluations": len(rows), "settled_paper_trades": len(settled),
            "reliable": len(settled) >= 5,
        })
        if name == "not_supplied":
            # An unknown bucket is not a measured sport/category/market signal.
            # Preserve the raw totals for audit but do not attribute ROI to it.
            metrics["unattributed_metrics"] = {
                key: metrics.get(key) for key in (
                    "cost_basis_usd", "pnl_usd", "roi_pct", "win_rate", "win_rate_ci95",
                    "max_drawdown_usd", "risk_reward_ratio",
                )
            }
            for key in ("cost_basis_usd", "pnl_usd", "roi_pct", "win_rate", "win_rate_ci95",
                        "max_drawdown_usd", "risk_reward_ratio"):
                metrics[key] = None
            metrics["reliable"] = False
            metrics["attribution_status"] = "missing_explicit_field"
        output.append(metrics)
    return sorted(output, key=lambda row: (
        row["roi_pct"] is None, -(row["roi_pct"] or 0.0), row[field]
    ))


def _calibration(result: dict[str, Any], game_ids: set[str]) -> dict[str, Any]:
    history = [row for row in result.get("prediction_history", [])
               if str(row.get("game_id") or "") in game_ids]
    # Older synthetic artifacts have p_model but no p_final.  Use the first
    # available model-prediction field and label it explicitly.  p_market is
    # deliberately excluded: it is a market quote, not a model prediction.
    field = "p_final"
    pairs: list[tuple[float, int]] = []
    for candidate in ("p_final", "p_model"):
        candidate_pairs = []
        for row in history:
            probability = _number(row.get(candidate))
            outcome = row.get("y")
            if probability is not None and outcome in (0, 1) and 0 <= probability <= 1:
                candidate_pairs.append((probability, int(outcome)))
        if candidate_pairs:
            field, pairs = candidate, candidate_pairs
            break
    metrics = probability_metrics(pairs)
    metrics["probability_field"] = field
    metrics["basis"] = (
        f"post-run diagnostic over pre-event {field} predictions; not trade ROI"
    )
    return metrics


def _experiment_files(roots: Iterable[str | Path]) -> list[Path]:
    files: set[Path] = set()
    for root in roots:
        path = Path(root)
        if path.is_file():
            files.add(path)
        elif path.is_dir():
            for candidate in path.rglob("*.json"):
                if candidate.name == "result.json" or candidate.name.startswith("walkforward_results"):
                    files.add(candidate)
    return sorted(files, key=lambda path: str(path))


def load_experiments(roots: Iterable[str | Path]) -> list[dict[str, Any]]:
    """Load and deduplicate frozen result artifacts without changing them."""
    selected: dict[tuple[str, ...], dict[str, Any]] = {}
    for path in _experiment_files(roots):
        payload = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(payload, dict) or not isinstance(payload.get("records"), list):
            continue
        strategy = payload.get("strategy") or {}
        strategy_id = strategy.get("strategy_id") or payload.get("strategy_id")
        if not strategy_id or not isinstance(strategy, dict):
            continue
        records_hash = sha256_json(payload["records"])
        strategy_hash = str(strategy.get("payload_sha256") or sha256_json(strategy))
        # Exact duplicate artifacts are common because result.json and an old
        # content-addressed walkforward file can contain the same records.
        key = (str(strategy_id), strategy_hash, records_hash)
        experiment = {
            "path": path, "payload": payload, "file_sha256": sha256_file(path),
            "records_sha256": records_hash, "strategy_sha256": strategy_hash,
        }
        previous = selected.get(key)
        if previous is None or (path.name == "result.json" and previous["path"].name != "result.json"):
            selected[key] = experiment
    return [selected[key] for key in sorted(selected)]


def select_canonical_experiments(experiments: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Select one readable result per frozen strategy/evidence version.

    Content-addressed walkforward files are preserved in ``history`` but do not
    repeatedly appear in the main leaderboard.  ``result.json`` is preferred;
    otherwise the latest source-generated timestamp and path break ties.
    """
    selected: dict[tuple[str, ...], dict[str, Any]] = {}
    for experiment in experiments:
        payload = experiment["payload"]
        strategy = payload.get("strategy") or {}
        strategy_id = str(strategy.get("strategy_id") or payload.get("strategy_id"))
        evidence_classes = tuple(sorted({record_evidence_class(row) for row in payload["records"]}))
        key = (strategy_id, experiment["strategy_sha256"], *evidence_classes)
        generated = payload.get("generated_at")
        generated = float(generated) if _number(generated) is not None else float("-inf")
        rank = (1 if experiment["path"].name == "result.json" else 0, generated, str(experiment["path"]))
        previous = selected.get(key)
        if previous is None or rank > previous[0]:
            selected[key] = (rank, experiment)
    return [value[1] for key, value in sorted(selected.items())]


def _experiment_metadata(experiment: dict[str, Any], *, canonical: bool) -> dict[str, Any]:
    payload = experiment["payload"]
    strategy = payload.get("strategy") or {}
    return {
        "strategy_id": str(strategy.get("strategy_id") or payload.get("strategy_id")),
        "source_path": _relative(experiment["path"]),
        "source_sha256": experiment["file_sha256"],
        "records_sha256": experiment["records_sha256"],
        "strategy_sha256": experiment["strategy_sha256"],
        "canonical": canonical,
    }


def _trade_details(
    records: list[dict[str, Any]], settled: list[dict[str, Any]],
    ledger_entries: Iterable[dict[str, Any]] | None,
) -> list[dict[str, Any]]:
    settled_ids = {id(row) for row in settled}
    entries = list(ledger_entries) if ledger_entries is not None else None
    details = []
    for record in records:
        if record.get("decision") != "BET":
            continue
        conditions = record.get("market_conditions") or {}
        entry_price = _number(record.get("entry_price_usd"))
        if entry_price is None:
            entry_price = _number(record.get("price_usd"))
        exit_price = _number(record.get("exit_price_usd"))
        if exit_price is None:
            exit_price = _number(conditions.get("exit_price_usd"))
        movement = _number(record.get("price_movement_usd"))
        category = (record.get("category") or record.get("sport_category")
                    or conditions.get("category") or conditions.get("market_category"))
        details.append({
            "game_id": record.get("game_id"), "ticker": record.get("ticker"),
            "league": record.get("league"), "event_type": record.get("event_type"),
            "category": category or "not_supplied",
            "market_type": (record.get("market_type") or conditions.get("market_type")
                            or "not_supplied"),
            "side": record.get("side"), "contracts": record.get("contracts"),
            "units": record.get("units"), "entry_price_usd": entry_price,
            "exit_price_usd": exit_price,
            "price_movement_usd": (
                movement if movement is not None else
                (exit_price - entry_price
                 if entry_price is not None and exit_price is not None else None)
            ),
            "entry_at": (record.get("entry_at") or record.get("published_at")
                         or record.get("evaluated_at")),
            "exit_at": (record.get("exit_at") or record.get("exit_time")
                        or record.get("settled_at")),
            "result_available_at": record.get("result_available_at"),
            "seconds_to_close_at_evaluation": _number(
                record.get("seconds_to_close_at_evaluation")),
            "execution_class": record.get("execution_class"),
            "evidence_class": record_evidence_class(record),
            "outcome": record.get("outcome"), "settled": record.get("settled") is True,
            "eligible_for_roi": id(record) in settled_ids,
            "stake_usd": _number(record.get("stake_usd")),
            "pnl_usd": _number(record.get("pnl_usd")),
            "trade_roi_pct": (
                _number(record.get("pnl_usd")) / _number(record.get("stake_usd")) * 100
                if _number(record.get("stake_usd")) is not None
                and _number(record.get("stake_usd")) > 0
                and _number(record.get("pnl_usd")) is not None else None
            ),
            "ev_per_contract": _number(record.get("ev_per_contract")),
            "gate_pass_fraction": _number(record.get("gate_pass_fraction")),
            "settlement_source": record.get("settlement_source"),
            "verified_demo_trade": record.get("verified_demo_trade") is True,
            "ledger_settlement": _matching_settlement(record, entries) if entries else None,
        })
    return details


def _field_availability(records: list[dict[str, Any]]) -> dict[str, int]:
    fields = {
        "entry_price_usd": lambda r: (
            _number(r.get("entry_price_usd")) if _number(r.get("entry_price_usd")) is not None
            else _number(r.get("price_usd"))
        ),
        "entry_at": lambda r: r.get("entry_at") or r.get("published_at") or r.get("evaluated_at"),
        "category": lambda r: (r.get("category") or r.get("sport_category")
                               or (r.get("market_conditions") or {}).get("category")),
        "market_type": lambda r: (r.get("market_type")
                                  or (r.get("market_conditions") or {}).get("market_type")),
        "exit_price_usd": lambda r: (_number(r.get("exit_price_usd"))
                                     if _number(r.get("exit_price_usd")) is not None
                                     else _number((r.get("market_conditions") or {}).get("exit_price_usd"))),
        "exit_at": lambda r: r.get("exit_at") or r.get("exit_time") or r.get("settled_at"),
        "price_movement_usd": lambda r: _number(r.get("price_movement_usd")),
        "result_available_at": lambda r: r.get("result_available_at"),
        "execution_class": lambda r: r.get("execution_class"),
        "evidence_class": lambda r: record_evidence_class(r),
    }
    return {name: sum(value(row) is not None for row in records)
            for name, value in fields.items()}


def _rows_from_experiments(experiments: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows = []
    for experiment in experiments:
        payload = experiment["payload"]
        strategy = payload.get("strategy") or {}
        strategy_id = str(strategy.get("strategy_id") or payload.get("strategy_id"))
        grouped: dict[str, list[dict[str, Any]]] = {}
        for record in payload["records"]:
            grouped.setdefault(record_evidence_class(record), []).append(record)
        ledger_entries = payload.get("ledger_entries")
        ledger_verification = verify_ledger(ledger_entries)
        for evidence, records in sorted(grouped.items()):
            records = _chronological(records)
            settled = eligible_settled_records(records, ledger_entries)
            metrics = trade_summary(settled)
            metrics["evaluations"] = len(records)
            game_ids = {str(row.get("game_id") or "") for row in records}
            strategy_payload = strategy.get("payload") or {}
            gate_rows = gate_summary(records)
            pass_fractions = [float(row["gate_pass_fraction"]) for row in records
                              if _number(row.get("gate_pass_fraction")) is not None]
            row = {
                "experiment_id": strategy_id + ":" + experiment["strategy_sha256"][:12]
                + ":" + experiment["records_sha256"][:12],
                "strategy_id": strategy_id,
                "strategy_sha256": experiment["strategy_sha256"],
                "evidence_class": evidence,
                "evidence_label": EVIDENCE_LABELS.get(evidence, evidence),
                "source_path": _relative(experiment["path"]),
                "source_sha256": experiment["file_sha256"],
                "records_sha256": experiment["records_sha256"],
                "evaluations": len(records),
                "paper_trades": sum(row.get("decision") == "BET" for row in records),
                "settled_paper_trades": len(settled),
                "rejected": sum(row.get("decision") == "REJECT" for row in records),
                "decision_counts": dict(Counter(str(row.get("decision") or "unknown") for row in records)),
                "cost_basis_usd": metrics["cost_basis_usd"],
                "paper_pnl_usd": metrics["pnl_usd"],
                "paper_roi_pct": metrics["roi_pct"],
                "win_rate": metrics["win_rate"],
                "win_rate_ci95": metrics["win_rate_ci95"],
                "max_drawdown_usd": metrics["max_drawdown_usd"],
                "max_drawdown_pct_of_bankroll": metrics["max_drawdown_pct_of_bankroll"],
                "profit_factor": metrics["profit_factor"],
                "risk_reward_ratio": metrics["risk_reward_ratio"],
                "mean_ev_per_contract": metrics["mean_ev_per_contract"],
                "mean_entry_price_usd": metrics["mean_entry_price_usd"],
                "invalid_settled_records": metrics["invalid_settled_records"],
                "excluded_settled_candidates": sum(settlement_exclusions(records, ledger_entries).values()),
                "settlement_exclusions": settlement_exclusions(records, ledger_entries),
                "ledger_verification": ledger_verification,
                "verified_demo_trades": len(settled) if evidence == VERIFIED_DEMO_EVIDENCE_CLASS else 0,
                "small_sample": len(settled) < 5,
                "reliable": len(settled) >= 5,
                "rank": None,
                "rank_scope": None,
                "rank_reason": None,
                "diagnostics": _return_diagnostics(settled),
                "calibration": _calibration(payload, game_ids),
                "gate_configuration": {
                    "gates_total": sorted({int(row["gates_total"]) for row in records
                                           if _number(row.get("gates_total")) is not None}),
                    "average_gate_pass_fraction": (
                        statistics.fmean(pass_fractions) if pass_fractions else None
                    ),
                    "thresholds": strategy_payload.get("thresholds", {}),
                },
                "gate_metrics": gate_rows,
                "league_metrics": _grouped(records, "league", ledger_entries),
                "event_type_metrics": _grouped(records, "event_type", ledger_entries),
                "category_metrics": _grouped(records, "category", ledger_entries),
                "market_type_metrics": _grouped(records, "market_type", ledger_entries),
                "market_metrics": _grouped(records, "ticker", ledger_entries),
                "trade_details": _trade_details(records, settled, ledger_entries),
                "field_availability": _field_availability(records),
                "strategy_payload": strategy_payload,
            }
            if not settled:
                exclusions = row["settlement_exclusions"]
                row["rank_reason"] = ("no eligible settled records"
                                      + (f"; excluded={exclusions}" if exclusions else ""))
            elif metrics["cost_basis_usd"] <= 0 or metrics["roi_pct"] is None:
                row["rank_reason"] = "ROI undefined: no positive settled cost basis"
            elif len(settled) < 5:
                row["rank_reason"] = f"small sample n={len(settled)} (<5); descriptive ROI only, not ranked"
            rows.append(row)
    return rows


def _rank(rows: list[dict[str, Any]], scope: str, evidence_classes: set[str]) -> list[dict[str, Any]]:
    eligible = [row for row in rows
                if row["evidence_class"] in evidence_classes
                and row["settled_paper_trades"] >= 5
                and row["paper_roi_pct"] is not None
                and row["cost_basis_usd"] > 0]
    eligible.sort(key=lambda row: (
        -float(row["paper_roi_pct"]), -float(row["paper_pnl_usd"] or 0.0), row["strategy_id"]
    ))
    for index, row in enumerate(eligible, 1):
        row["rank"] = index
        row["rank_scope"] = scope
        row["rank_reason"] = None
    return eligible


def audit_sources(
    experiments: list[dict[str, Any]], as_of_date: str = RESEARCH_REFERENCE_DATE,
) -> list[dict[str, Any]]:
    """Record timestamp/source anomalies without changing any source artifact."""
    try:
        reference = datetime.fromisoformat(as_of_date).replace(tzinfo=timezone.utc)
    except ValueError as exc:
        raise ValueError("as_of_date must be an ISO calendar date") from exc
    cutoff = reference.timestamp() + 24 * 60 * 60 - 1
    audit = []
    for experiment in experiments:
        payload = experiment["payload"]
        through = _timestamp(payload.get("data_through"))
        generated = _timestamp(payload.get("generated_at"))
        flags = []
        if through is not None and through > cutoff:
            flags.append("data_through_after_research_reference_date")
        if generated is not None and generated > cutoff:
            flags.append("generated_at_after_research_reference_date")
        if through is not None and generated is not None and through > generated:
            flags.append("data_through_after_generated_at")
        audit.append({
            "source_path": _relative(experiment["path"]),
            "source_sha256": experiment["file_sha256"],
            "data_through": payload.get("data_through"),
            "generated_at": payload.get("generated_at"),
            "generated_at_basis": payload.get("generated_at_basis"),
            "mode": payload.get("mode"),
            "status": "FLAGGED_FOR_REVIEW" if flags else "OK",
            "flags": flags,
        })
    return audit


def audit_gate_ablation(path: str | Path | None = None) -> dict[str, Any] | None:
    """Summarize an existing ablation artifact; never execute or modify it."""
    if path is None:
        return None
    source = Path(path)
    if not source.exists():
        return {"source_path": _relative(source), "status": "MISSING", "flags": ["artifact_missing"]}
    payload = json.loads(source.read_text(encoding="utf-8"))
    input_summary = payload.get("input") or {}
    fields = ("records", "picks", "trade_records", "provenance_ok", "settled_picks",
              "verified_outcomes", "synthetic_or_seed_records", "recorded_pnl_without_settled_pick",
              "closed_or_early_exit_without_verified_outcome")
    return {
        "source_path": _relative(source), "source_sha256": sha256_file(source),
        "status": payload.get("status") or "UNKNOWN",
        "reason": payload.get("reason"), "input": {key: input_summary.get(key) for key in fields},
        "requirements": payload.get("requirements") or {},
        "live_execution": payload.get("live_execution"), "paper_only": payload.get("paper_only"),
        "flags": ["no_new_ablation_run_performed"] if payload.get("status") == "INSUFFICIENT_SAMPLE" else [],
    }


def build_report(
    experiments: list[dict[str, Any]], *,
    as_of_date: str = RESEARCH_REFERENCE_DATE,
    gate_ablation_path: str | Path | None = None,
) -> dict[str, Any]:
    canonical = select_canonical_experiments(experiments)
    canonical_paths = {experiment["path"] for experiment in canonical}
    rows = _rows_from_experiments(canonical)
    rankings = {
        "archived_demo": _rank(rows, "archived_demo", {"kalshi_demo_archive"}),
        "official_paper": _rank(rows, "official_paper", {"official_verified", "paper"}),
        "synthetic_paper": _rank(rows, "synthetic_paper", {SYNTHETIC_EVIDENCE_CLASS}),
        "verified_demo": _rank(rows, "verified_demo", {VERIFIED_DEMO_EVIDENCE_CLASS}),
    }
    unranked = [row for row in rows if row["rank"] is None]
    by_league = []
    by_event_type = []
    for row in rows:
        for field, destination in (("league_metrics", by_league), ("event_type_metrics", by_event_type)):
            for metrics in row[field]:
                destination.append({
                    "strategy_id": row["strategy_id"], "evidence_class": row["evidence_class"],
                    "source_path": row["source_path"], "experiment_id": row["experiment_id"],
                    **metrics,
                })
    source_through = sorted({str(experiment["payload"].get("data_through"))
                             for experiment in experiments
                             if experiment["payload"].get("data_through") is not None})
    return {
        "schema_version": SCHEMA_VERSION,
        "basis": (
            "Offline recomputation from frozen result JSON. ROI = settled paper PnL / positive settled stake. "
            "Rejected counterfactuals and malformed/unverified settlements are excluded. Synthetic fixtures, "
            "archived DEMO paper records, and verified DEMO fills are separate ranking scopes; no composite score. "
            "An ROI rank requires at least five eligible settled trades; smaller samples are descriptive only."
        ),
        "experiments": rows,
        "artifact_inventory": [
            _experiment_metadata(experiment, canonical=experiment["path"] in canonical_paths)
            for experiment in experiments
        ],
        "rankings": rankings,
        "unranked": unranked,
        "by_league": by_league,
        "by_event_type": by_event_type,
        "source_data_through": source_through,
        "research_reference_date": as_of_date,
        "source_audit": audit_sources(experiments, as_of_date),
        "gate_ablation_audit": audit_gate_ablation(gate_ablation_path),
        "generated_at_basis": "source-derived only; no wall-clock timestamp is used for reproducibility",
        "orders_placed": 0,
        "verified_demo_trades": sum(row["verified_demo_trades"] for row in rows),
        "small_sample_threshold": 5,
    }


def _fmt(value: Any, digits: int = 4) -> str:
    if value is None:
        return "—"
    if isinstance(value, float):
        return f"{value:.{digits}f}"
    return str(value)


def _pct(value: Any) -> str:
    return "—" if value is None else f"{value:.2%}"


def _ci(values: list[Any]) -> str:
    if len(values) != 2 or values[0] is None or values[1] is None:
        return "—"
    return f"{_pct(values[0])}–{_pct(values[1])}"


def _numeric_ci(values: list[Any]) -> str:
    if len(values) != 2 or values[0] is None or values[1] is None:
        return "—"
    return f"{_fmt(values[0])}–{_fmt(values[1])}"


def _row_table(rows: list[dict[str, Any]], *, synthetic: bool = False) -> list[str]:
    lines = [
        "| Rank | Strategy | Evidence | Settled | Cost $ | PnL $ | ROI % | Win rate (95% CI) | Mean EV/contract | Max DD $ | Risk/reward | Small n |",
        "|---:|---|---|---:|---:|---:|---:|---|---:|---:|---:|---|",
    ]
    for row in rows:
        lines.append(
            f"| {row['rank'] if row['rank'] is not None else '—'} | `{row['strategy_id']}` | "
            f"{row['evidence_class']} | {row['settled_paper_trades']} | {_fmt(row['cost_basis_usd'])} | "
            f"{_fmt(row['paper_pnl_usd'])} | {_fmt(row['paper_roi_pct'])} | "
            f"{_pct(row['win_rate'])} ({_ci(row['win_rate_ci95'])}) | "
            f"{_fmt(row['mean_ev_per_contract'])} | {_fmt(row['max_drawdown_usd'])} | "
            f"{_fmt(row['risk_reward_ratio'])} | {'yes' if row['small_sample'] else 'no'} |"
        )
    return lines


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# ROI & strategy research — reproducible leaderboard", "",
        "> OFFLINE / READ-ONLY. No orders or verified demo fills are created by this report. "
        "ROI is calculated only from explicitly settled records with positive stake and valid evidence.", "",
        "## Bottom line", "",
        "| Ranking scope | Ranked strategies (n≥5) | Settled trades | Interpretation |",
        "|---|---:|---:|---|",
    ]
    for scope, label in (("archived_demo", "Archived-DEMO paper"),
                         ("official_paper", "Official / generic paper"),
                         ("synthetic_paper", "Synthetic mechanism test"),
                         ("verified_demo", "Verified DEMO fills")):
        ranked = report["rankings"][scope]
        settled = sum(row["settled_paper_trades"] for row in report["experiments"]
                      if (scope == "archived_demo" and row["evidence_class"] == "kalshi_demo_archive")
                      or (scope == "official_paper" and row["evidence_class"] in {"official_verified", "paper"})
                      or (scope == "synthetic_paper" and row["evidence_class"] == SYNTHETIC_EVIDENCE_CLASS)
                      or (scope == "verified_demo" and row["evidence_class"] == VERIFIED_DEMO_EVIDENCE_CLASS))
        interpretation = (
            "Ranked only where at least five eligible settled trades exist."
            if ranked else "No strategy meets the eligible-settled n≥5 ranking rule."
        )
        lines.append(f"| {label} | {len(ranked)} | {settled} | {interpretation} |")
    for scope, title, classes in (
        ("archived_demo", "Archived-DEMO paper ROI", {"kalshi_demo_archive"}),
        ("official_paper", "Official / generic paper ROI", {"official_verified", "paper"}),
    ):
        lines += ["", f"## {title}", ""]
        ranked = report["rankings"][scope]
        if ranked:
            lines += _row_table(ranked)
        else:
            lines.append(f"_No {title.lower()} strategy meets the eligible-settled n≥5 ranking rule._")
        unranked = [row for row in report["unranked"] if row["evidence_class"] in classes]
        if unranked:
            lines += ["", "### Descriptive / unranked rows", "",
                      "| Strategy | Evidence | Evaluations | Settled | Descriptive ROI % | Reason |",
                      "|---|---|---:|---:|---:|---|"]
            for row in unranked:
                lines.append(f"| `{row['strategy_id']}` | {row['evidence_class']} | {row['evaluations']} | "
                             f"{row['settled_paper_trades']} | {_fmt(row['paper_roi_pct'])} | {row['rank_reason']} |")
    lines += ["", "## Synthetic mechanism-test ROI — not a trading claim", "",
              "These rows use synthetic fixtures and paper execution only. They must not be interpreted as "
              "verified market, DEMO-fill, or official-settlement performance.", ""]
    synthetic = report["rankings"]["synthetic_paper"]
    if synthetic:
        lines += _row_table(synthetic, synthetic=True)
    else:
        lines.append("_No synthetic strategy meets the eligible-settled n≥5 ranking rule._")
    synthetic_unranked = [row for row in report["unranked"]
                          if row["evidence_class"] == SYNTHETIC_EVIDENCE_CLASS]
    if synthetic_unranked:
        lines += ["", "### Synthetic descriptive / unranked rows", "",
                  "| Strategy | Evaluations | Settled | Descriptive ROI % | Reason |",
                  "|---|---:|---:|---:|---|"]
        for row in synthetic_unranked:
            lines.append(f"| `{row['strategy_id']}` | {row['evaluations']} | {row['settled_paper_trades']} | "
                         f"{_fmt(row['paper_roi_pct'])} | {row['rank_reason']} |")
    lines += ["", "## Verified DEMO fills", ""]
    verified = report["rankings"]["verified_demo"]
    if verified:
        lines += _row_table(verified)
    else:
        lines.append(f"_Verified DEMO fills in the canonical frozen ROI inputs: {report['verified_demo_trades']}. No verified-demo ROI ranking is available._")
    verified_unranked = [row for row in report["unranked"]
                         if row["evidence_class"] == VERIFIED_DEMO_EVIDENCE_CLASS]
    if verified_unranked:
        lines += ["", "### Verified-demo descriptive / unranked rows", "",
                  "| Strategy | Evaluations | Settled | Descriptive ROI % | Reason |",
                  "|---|---:|---:|---:|---|"]
        for row in verified_unranked:
            lines.append(f"| `{row['strategy_id']}` | {row['evaluations']} | {row['settled_paper_trades']} | "
                         f"{_fmt(row['paper_roi_pct'])} | {row['rank_reason']} |")
    lines += ["", "## Risk, EV, and prediction diagnostics", "",
              "EV intervals and calibration values are descriptive diagnostics, not proof of profitability.", ""]
    lines += _diagnostics_table(report)
    lines += ["", "## Performance by league and event type", "",
              "Only settled records contribute PnL/ROI; evaluations and rejected records remain visible.", "",
              "| Strategy | Evidence | League | Evaluations | Settled | ROI % | Win rate | Max DD $ | Reliable n≥5 |",
              "|---|---|---|---:|---:|---:|---:|---:|---|"]
    for row in report["by_league"]:
        lines.append(f"| `{row['strategy_id']}` | {row['evidence_class']} | {row.get('league', 'unknown')} | "
                     f"{row['evaluations']} | {row['settled_paper_trades']} | {_fmt(row['roi_pct'])} | "
                     f"{_pct(row['win_rate'])} | {_fmt(row['max_drawdown_usd'])} | {'yes' if row['reliable'] else 'no'} |")
    lines += ["", "### Event type", "",
              "| Strategy | Evidence | Event type | Evaluations | Settled | ROI % | Win rate | Reliable n≥5 |",
              "|---|---|---|---:|---:|---:|---:|---|"]
    for row in report["by_event_type"]:
        lines.append(f"| `{row['strategy_id']}` | {row['evidence_class']} | {row.get('event_type', 'unknown')} | "
                     f"{row['evaluations']} | {row['settled_paper_trades']} | {_fmt(row['roi_pct'])} | "
                     f"{_pct(row['win_rate'])} | {'yes' if row['reliable'] else 'no'} |")
    lines += ["", "### Category and market-type coverage", "",
              "`not_supplied` means the frozen artifact did not contain an explicit category/market-type field; no category is inferred from a ticker.", "",
              "| Strategy | Evidence | Dimension | Value | Evaluations | Settled | ROI % | Reliable n≥5 |",
              "|---|---|---|---|---:|---:|---:|---|"]
    for row in report["experiments"]:
        for dimension, metrics in (("category", row["category_metrics"]),
                                   ("market_type", row["market_type_metrics"])):
            for metric in metrics:
                lines.append(f"| `{row['strategy_id']}` | {row['evidence_class']} | {dimension} | "
                             f"{metric.get(dimension, 'not_supplied')} | {metric['evaluations']} | "
                             f"{metric['settled_paper_trades']} | {_fmt(metric['roi_pct'])} | "
                             f"{'yes' if metric['reliable'] else 'no'} |")
    lines += ["", "## Gate-configuration diagnostics", "",
              "Gate pass rates describe decisions, not proof of profitability. Threshold changes require a new frozen strategy ID.", "",
              "| Strategy | Evidence | Gates total | Average pass fraction | Failed gates |",
              "|---|---|---|---:|---|"]
    for row in report["experiments"]:
        configuration = row["gate_configuration"]
        failed = row["gate_metrics"].get("failed_gate_counts", {})
        lines.append(f"| `{row['strategy_id']}` | {row['evidence_class']} | "
                     f"{','.join(map(str, configuration['gates_total'])) or '—'} | "
                     f"{_pct(configuration['average_gate_pass_fraction'])} | "
                     f"{json.dumps(failed, sort_keys=True)} |")
    lines += ["", "## Source and execution-field audit", "",
              "Missing exit/category/market fields are not inferred. `result_available_at` is settlement availability, not an exit fill.", "",
              "| Strategy | Evidence | Evaluations | Entry price | Exit price | Exit time | Category | Market type |",
              "|---|---|---:|---:|---:|---:|---:|---:|"]
    for row in report["experiments"]:
        available = row["field_availability"]
        lines.append(f"| `{row['strategy_id']}` | {row['evidence_class']} | {row['evaluations']} | "
                     f"{available['entry_price_usd']} | {available['exit_price_usd']} | "
                     f"{available['exit_at']} | {available['category']} | {available['market_type']} |")
    lines += ["", "### Source timestamp review", "",
              f"Reference date for this frozen audit: `{report['research_reference_date']}`.", "",
              "| Source | Data through | Generated at | Status | Flags |", "|---|---|---|---|---|"]
    for source in report["source_audit"]:
        lines.append(f"| `{source['source_path']}` | {source['data_through']} | {source['generated_at']} | "
                     f"{source['status']} | {', '.join(source['flags']) or '—'} |")
    ablation = report.get("gate_ablation_audit")
    if ablation:
        lines += ["", "## Existing gate-ablation evidence — no new run", "",
                  f"**{ablation['status']}** — {ablation.get('reason') or 'no reason supplied'}", "",
                  "| Records | Settled picks | Verified outcomes | Synthetic/seed | Required settled picks |",
                  "|---:|---:|---:|---:|---:|"]
        input_summary = ablation.get("input") or {}
        requirements = ablation.get("requirements") or {}
        lines.append(f"| {input_summary.get('records')} | {input_summary.get('settled_picks')} | "
                     f"{input_summary.get('verified_outcomes')} | {input_summary.get('synthetic_or_seed_records')} | "
                     f"{requirements.get('min_settled_picks')} |")
        lines += ["", f"Source: `{ablation['source_path']}`; no threshold or gate was changed.", ""]
    lines += ["", "## Reproduce", "", "```bash",
              "python3 -m sh_4262360a.roi_analysis \\",
              "  --output-dir research/arena-demo-replay/roi",
              "```", "",
              "The command reads only the frozen JSON artifacts, recomputes all metrics, and writes "
              "`leaderboard.json`, `leaderboard.md`, and `manifest.json` under the output directory. "
              "Input and record hashes are recorded below for audit. Historical artifact inventory (including "
              "content-addressed duplicates) is in `manifest.json`; it is not repeated in the main tables.", "",
              "## Canonical input fingerprints", "",
              "| Source | Result SHA-256 | Records SHA-256 | Strategy SHA-256 |",
              "|---|---|---|---|"]
    for row in report["experiments"]:
        lines.append(f"| `{row['source_path']}` | `{row['source_sha256'][:16]}…` | "
                     f"`{row['records_sha256'][:16]}…` | `{row['strategy_sha256'][:16]}…` |")
    lines += ["", "## Interpretation rules", "",
              "- A zero-trade result is not a zero-ROI result; it is unranked.",
              "- Negative synthetic ROI is retained as an unsuccessful experiment, not hidden or promoted as live evidence.",
              "- Confidence intervals and EV diagnostics are descriptive; small samples do not establish statistical significance.",
              "- No profitability, win-rate, drawdown, ROI, or composite ranking is claimed for verified DEMO trading without verified fills and settlements.", ""]
    return "\n".join(lines)


def _root_scope_rows(report: dict[str, Any], scope: str) -> list[dict[str, Any]]:
    classes = {
        "archived_demo": {"kalshi_demo_archive"},
        "official_paper": {"official_verified", "paper"},
        "synthetic_paper": {SYNTHETIC_EVIDENCE_CLASS},
        "verified_demo": {VERIFIED_DEMO_EVIDENCE_CLASS},
    }[scope]
    rows = [row for row in report["experiments"] if row["evidence_class"] in classes]
    return sorted(rows, key=lambda row: (
        row["rank"] is None, row["rank"] if row["rank"] is not None else 0,
        row["strategy_id"], row["evidence_class"],
    ))


def _root_scope_table(rows: list[dict[str, Any]]) -> list[str]:
    lines = [
        "| Rank | Strategy | Evidence | Evaluations | Paper trades | Settled | Cost $ | PnL $ | ROI % | Win rate | Avg gates | Verified demo | Rank reason |",
        "|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for row in rows:
        lines.append(
            f"| {row['rank'] if row['rank'] is not None else '—'} | `{row['strategy_id']}` | "
            f"{row['evidence_class']} | {row['evaluations']} | {row['paper_trades']} | "
            f"{row['settled_paper_trades']} | {_fmt(row['cost_basis_usd'])} | {_fmt(row['paper_pnl_usd'])} | "
            f"{_fmt(row['paper_roi_pct'])} | {_pct(row['win_rate'])} | "
            f"{_pct(row['gate_configuration']['average_gate_pass_fraction'])} | "
            f"{row['verified_demo_trades']} | {row['rank_reason'] or '—'} |"
        )
    return lines


def _diagnostics_table(report: dict[str, Any]) -> list[str]:
    lines = [
        "| Strategy | Evidence | Settled | Max DD $ | Risk/reward | Mean EV/contract | EV 95% CI | Realized return 95% CI | EV CI > 0 | Prediction field | Brier | Log loss | Prediction n |",
        "|---|---|---:|---:|---:|---:|---|---|---|---|---:|---:|---:|",
    ]
    for row in report["experiments"]:
        diagnostics = row["diagnostics"]
        ev = diagnostics["pre_trade_ev_per_contract"]
        realized = diagnostics["realized_return_per_stake"]
        calibration = row["calibration"]
        if isinstance(calibration.get("p_final"), dict):
            calibration = calibration["p_final"]
        lines.append(
            f"| `{row['strategy_id']}` | {row['evidence_class']} | {row['settled_paper_trades']} | "
            f"{_fmt(row['max_drawdown_usd'])} | {_fmt(row['risk_reward_ratio'])} | "
            f"{_fmt(row['mean_ev_per_contract'])} | {_numeric_ci(ev['ci95'])} | "
            f"{_ci(realized['ci95'])} | {'yes' if diagnostics['positive_ev_ci95'] else 'no'} | "
            f"{_fmt(calibration.get('probability_field', 'p_final'))} | "
            f"{_fmt(calibration.get('brier'))} | {_fmt(calibration.get('log_loss'))} | "
            f"{calibration.get('n', 0)} |"
        )
    return lines


def render_root_leaderboard(report: dict[str, Any]) -> str:
    lines = [
        "# ROI leaderboard — Kalshi research (DEMO only)", "",
        "> **READ-ONLY / NO ORDERS.** This is an offline recomputation from frozen result JSON. "
        "Archived-DEMO quotes, official/paper settlements, synthetic fixtures, and verified DEMO fills are separate evidence scopes.", "",
        f"Research reference date: `{report['research_reference_date']}`. "
        "A rank requires **at least five eligible settled trades**; smaller samples are descriptive only. "
        "ROI is `settled PnL / positive settled stake`, not a probability or a verified-trading claim.", "",
        "## Archived-DEMO paper ROI", "",
    ]
    archived = _root_scope_rows(report, "archived_demo")
    lines += _root_scope_table(archived) if archived else ["_No archived-DEMO result artifacts._"]
    lines += ["", "## Official / generic paper ROI", ""]
    official = _root_scope_rows(report, "official_paper")
    lines += _root_scope_table(official) if official else ["_No official/generic paper result artifacts._"]
    lines += ["", "## Synthetic-paper mechanism tests — not trading evidence", ""]
    synthetic = _root_scope_rows(report, "synthetic_paper")
    lines += _root_scope_table(synthetic) if synthetic else ["_No synthetic-paper result artifacts._"]
    lines += ["", "## Verified DEMO fills", ""]
    verified = _root_scope_rows(report, "verified_demo")
    if verified:
        lines += _root_scope_table(verified)
    else:
        lines.append(f"_Verified DEMO fills in the canonical frozen ROI inputs: {report['verified_demo_trades']}. No verified-demo ROI ranking is available._")
    lines += ["", "## Scope of the verified-DEMO count", "",
              "The count covers only the canonical frozen result JSON files listed in the ROI manifest. "
              "Legacy trade reports/database rows are not silently promoted to verified settlements; "
              "early exits and open/resting records require explicit verified fill and settlement evidence before ROI ranking.", ""]
    lines += ["", "## Risk, EV, and prediction diagnostics", "",
              "EV intervals are descriptive normal-approximation diagnostics, not proof of statistical significance. "
              "Brier/log-loss values are post-run diagnostics over pre-event predictions, not trade ROI.", ""]
    lines += _diagnostics_table(report)
    lines += ["", "## Trade-level field coverage", "",
              "Counts below cover BET records only. A quoted price on a REJECT decision is not an entry fill; "
              "`result_available_at` is settlement availability, not an exit fill. Full trade rows and per-trade ROI are in [ROI_BY_SIGNAL.md](ROI_BY_SIGNAL.md).", "",
              "| Strategy | Evidence | BET | Settled | BET entry-price fields | BET exit-price fields | BET price-movement fields | BET exit-time fields | BET trade-ROI fields |",
              "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for row in report["experiments"]:
        details = row["trade_details"]
        lines.append(
            f"| `{row['strategy_id']}` | {row['evidence_class']} | {len(details)} | "
            f"{row['settled_paper_trades']} | "
            f"{sum(detail.get('entry_price_usd') is not None for detail in details)} | "
            f"{sum(detail.get('exit_price_usd') is not None for detail in details)} | "
            f"{sum(detail.get('price_movement_usd') is not None for detail in details)} | "
            f"{sum(detail.get('exit_at') is not None for detail in details)} | "
            f"{sum(detail.get('trade_roi_pct') is not None for detail in details)} |"
        )
    lines += ["", "## FLAGGED FOR REVIEW", ""]
    flagged_sources = [source for source in report["source_audit"] if source["status"] != "OK"]
    if flagged_sources:
        for source in flagged_sources:
            lines.append(f"- `{source['source_path']}`: {', '.join(source['flags'])}; retain as a labelled historical mechanism test, not current verified evidence.")
    else:
        lines.append("- No source timestamp flags in the canonical input set.")
    ablation = report.get("gate_ablation_audit")
    if ablation:
        lines.append(f"- Gate ablation: **{ablation['status']}**. {ablation.get('reason') or ''} No new ablation run was performed.")
    lines += [
        "- Frozen artifacts do not supply exit prices, explicit exit times, or category/market-type labels; those fields remain `not_supplied`/null rather than being inferred.",
        "- The pre-existing `research/arena-demo-replay/leaderboard.md` is retained unchanged as historical evidence. Its zero-trade rank defect is corrected in future replay output and in this new ROI report.",
        "", "## Reproduce and audit", "",
        "```bash",
        "python3 -m sh_4262360a.roi_analysis \\",
        "  --output-dir research/arena-demo-replay/roi",
        "```", "",
        "Detailed metrics, trade-level fields, all input fingerprints, and the complete artifact inventory: "
        "[research/arena-demo-replay/roi/leaderboard.md](research/arena-demo-replay/roi/leaderboard.md). "
        "Signal/category tables: [ROI_BY_SIGNAL.md](ROI_BY_SIGNAL.md).", "",
    ]
    return "\n".join(lines)


def render_root_signals(report: dict[str, Any]) -> str:
    lines = [
        "# ROI by signal, sport, event, and market", "",
        "> Synthetic rows are mechanism tests only. Archived-DEMO rows have no verified fills. "
        "A blank/`—` ROI means no eligible settled sample; it never means zero percent ROI.", "",
        "## Sport and event-type ROI", "",
        "| Strategy | Evidence | Dimension | Signal | Evaluations | Settled | Cost $ | PnL $ | ROI % | Win rate | Max DD $ | Risk/reward | Avg gates | Reliable n≥5 |",
        "|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for dimension, rows in (("league", report["by_league"]),
                            ("event_type", report["by_event_type"])):
        for metric in rows:
            strategy_row = next(row for row in report["experiments"]
                                if row["experiment_id"] == metric["experiment_id"]
                                and row["source_path"] == metric["source_path"])
            value = metric.get(dimension, "not_supplied")
            lines.append(
                f"| `{metric['strategy_id']}` | {metric['evidence_class']} | {dimension} | {value} | "
                f"{metric['evaluations']} | {metric['settled_paper_trades']} | "
                f"{_fmt(metric['cost_basis_usd'])} | {_fmt(metric['pnl_usd'])} | {_fmt(metric['roi_pct'])} | "
                f"{_pct(metric['win_rate'])} | {_fmt(metric['max_drawdown_usd'])} | "
                f"{_fmt(metric['risk_reward_ratio'])} | "
                f"{_pct(strategy_row['gate_configuration']['average_gate_pass_fraction'])} | "
                f"{'yes' if metric['reliable'] else 'no'} |"
            )
    lines += ["", "## Explicit category and market-type fields", "",
              "The current frozen artifacts do not provide these labels for the non-sports Kalshi categories. "
              "No weather, culture, election, politics, mentions, crypto, economics, finance, commodity, company, technology, or science ROI is invented.", "",
              "| Strategy | Evidence | Dimension | Signal | Evaluations | Settled | ROI % | Reliable n≥5 |",
              "|---|---|---|---|---:|---:|---:|---|"]
    for row in report["experiments"]:
        for dimension, metrics in (("category", row["category_metrics"]),
                                   ("market_type", row["market_type_metrics"])):
            for metric in metrics:
                lines.append(f"| `{row['strategy_id']}` | {row['evidence_class']} | {dimension} | "
                             f"{metric.get(dimension, 'not_supplied')} | {metric['evaluations']} | "
                             f"{metric['settled_paper_trades']} | {_fmt(metric['roi_pct'])} | "
                             f"{'yes' if metric['reliable'] else 'no'} |")
    lines += ["", "## Market/ticker ROI (settled signals)", "",
              "Only tickers with at least one eligible settled paper trade are shown here; zero-trade tickers remain in the detailed JSON. "
              "Ticker rows are descriptive only and are not ranked; current one-trade ticker samples are not reliable evidence.", "",
              "| Strategy | Evidence | Ticker | Evaluations | Settled | Cost $ | PnL $ | ROI % | Win rate | Max DD $ | Risk/reward | Reliable n≥5 |",
              "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for row in report["experiments"]:
        for metric in row["market_metrics"]:
            if metric["settled_paper_trades"] <= 0:
                continue
            lines.append(f"| `{row['strategy_id']}` | {row['evidence_class']} | `{metric.get('ticker', 'not_supplied')}` | "
                         f"{metric['evaluations']} | {metric['settled_paper_trades']} | "
                         f"{_fmt(metric['cost_basis_usd'])} | {_fmt(metric['pnl_usd'])} | {_fmt(metric['roi_pct'])} | "
                         f"{_pct(metric['win_rate'])} | {_fmt(metric['max_drawdown_usd'])} | "
                         f"{_fmt(metric['risk_reward_ratio'])} | {'yes' if metric['reliable'] else 'no'} |")
    lines += ["", "## Trade-level entry/exit, timing, and price movement", "",
              "`—` means the frozen record did not supply the field. Settlement availability is not an exit fill.", "",
              "| Strategy | Evidence | Ticker | League | Market | Side | Entry $ | Exit $ | Δ price $ | Entry time | Exit time | Result available | Seconds to close | Outcome | ROI eligible | Trade ROI % | EV/contract | PnL $ |",
              "|---|---|---|---|---|---|---:|---:|---:|---|---|---|---:|---|---|---:|---:|---:|"]
    for row in report["experiments"]:
        for detail in row["trade_details"]:
            lines.append(
                f"| `{row['strategy_id']}` | {row['evidence_class']} | `{detail.get('ticker') or 'not_supplied'}` | "
                f"{_fmt(detail.get('league'))} | {_fmt(detail.get('event_type'))} | {_fmt(detail.get('side'))} | "
                f"{_fmt(detail.get('entry_price_usd'))} | {_fmt(detail.get('exit_price_usd'))} | "
                f"{_fmt(detail.get('price_movement_usd'))} | {_fmt(detail.get('entry_at'))} | "
                f"{_fmt(detail.get('exit_at'))} | {_fmt(detail.get('result_available_at'))} | "
                f"{_fmt(detail.get('seconds_to_close_at_evaluation'), 1)} | {_fmt(detail.get('outcome'))} | "
                f"{'yes' if detail['eligible_for_roi'] else 'no'} | "
                f"{_fmt(detail.get('trade_roi_pct'))} | {_fmt(detail.get('ev_per_contract'))} | "
                f"{_fmt(detail.get('pnl_usd'))} |"
            )
    lines += ["", "## Gate and execution audit", "",
              "| Strategy | Evidence | BET / REJECT | Gates | Avg pass fraction | Failed gates | Quoted price fields (all decisions) | Exit price fields (all decisions) | Exit-time fields (all decisions) |",
              "|---|---|---:|---:|---:|---|---|---:|---:|---:|"]
    for row in report["experiments"]:
        available = row["field_availability"]
        lines.append(f"| `{row['strategy_id']}` | {row['evidence_class']} | "
                     f"{row['paper_trades']} / {row['rejected']} | "
                     f"{','.join(map(str, row['gate_configuration']['gates_total'])) or '—'} | "
                     f"{_pct(row['gate_configuration']['average_gate_pass_fraction'])} | "
                     f"{json.dumps(row['gate_metrics'].get('failed_gate_counts', {}), sort_keys=True)} | "
                     f"{available['entry_price_usd']}/{row['evaluations']} | {available['exit_price_usd']}/{row['evaluations']} | "
                     f"{available['exit_at']}/{row['evaluations']} |")
    ablation = report.get("gate_ablation_audit")
    if ablation:
        lines += ["", "## Gate-ablation status", "",
                  f"**{ablation['status']}**: {ablation.get('reason') or ''}", "",
                  f"Input: {ablation.get('input')}; requirements: {ablation.get('requirements')}. No new experiment was run.", ""]
    lines += ["", "## Source fingerprints", "",
              "| Strategy | Evidence | Source | Result SHA-256 | Records SHA-256 | Strategy SHA-256 |",
              "|---|---|---|---|---|---|"]
    for row in report["experiments"]:
        lines.append(f"| `{row['strategy_id']}` | {row['evidence_class']} | `{row['source_path']}` | "
                     f"`{row['source_sha256']}` | `{row['records_sha256']}` | `{row['strategy_sha256']}` |")
    lines.append("")
    return "\n".join(lines)


def write_root_tables(report: dict[str, Any], root_dir: str | Path = REPO_ROOT) -> dict[str, Path]:
    root = Path(root_dir)
    root.mkdir(parents=True, exist_ok=True)
    paths = {"leaderboard": root / "ROI_LEADERBOARD.md", "signals": root / "ROI_BY_SIGNAL.md"}
    for key, content in (("leaderboard", render_root_leaderboard(report)),
                         ("signals", render_root_signals(report))):
        temporary = paths[key].with_suffix(".md.tmp")
        temporary.write_text(content, encoding="utf-8")
        temporary.replace(paths[key])
    return paths


def render_manifest(report: dict[str, Any]) -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "basis": report["basis"],
        "source_data_through": report["source_data_through"],
        "research_reference_date": report["research_reference_date"],
        "source_audit": report["source_audit"],
        "gate_ablation_audit": report.get("gate_ablation_audit"),
        "generated_at_basis": report["generated_at_basis"],
        "inputs": report.get("artifact_inventory", []),
        "leaderboard_experiments": [
            {
                "strategy_id": row["strategy_id"], "evidence_class": row["evidence_class"],
                "source_path": row["source_path"], "source_sha256": row["source_sha256"],
                "records_sha256": row["records_sha256"], "strategy_sha256": row["strategy_sha256"],
                "experiment_id": row["experiment_id"],
            }
            for row in report["experiments"]
        ],
        "orders_placed": 0,
        "verified_demo_trades": report["verified_demo_trades"],
    }


def write_report(report: dict[str, Any], output_dir: str | Path) -> dict[str, Path]:
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    paths = {
        "json": output / "leaderboard.json",
        "markdown": output / "leaderboard.md",
        "manifest": output / "manifest.json",
    }
    temporary = paths["json"].with_suffix(".json.tmp")
    temporary.write_text(json.dumps(report, indent=2, sort_keys=True, default=str) + "\n", encoding="utf-8")
    temporary.replace(paths["json"])
    paths["markdown"].write_text(render_markdown(report), encoding="utf-8")
    temporary = paths["manifest"].with_suffix(".json.tmp")
    temporary.write_text(json.dumps(render_manifest(report), indent=2, sort_keys=True, default=str) + "\n", encoding="utf-8")
    temporary.replace(paths["manifest"])
    return paths


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", action="append", default=[], help="result file or directory; repeatable")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--as-of-date", default=RESEARCH_REFERENCE_DATE,
                        help="ISO date used only for source timestamp review")
    parser.add_argument("--gate-ablation", type=Path, default=DEFAULT_GATE_ABLATION,
                        help="existing ablation JSON to summarize; never executed")
    args = parser.parse_args(argv)
    roots = args.input or list(DEFAULT_INPUTS)
    experiments = load_experiments(roots)
    if not experiments:
        parser.error("no frozen result JSON artifacts found")
    report = build_report(
        experiments, as_of_date=args.as_of_date, gate_ablation_path=args.gate_ablation,
    )
    paths = write_report(report, args.output_dir)
    root_paths = write_root_tables(report)
    print(json.dumps({
        "ok": True, "experiments": len(report["experiments"]),
        "archived_demo_ranked": len(report["rankings"]["archived_demo"]),
        "official_paper_ranked": len(report["rankings"]["official_paper"]),
        "synthetic_ranked": len(report["rankings"]["synthetic_paper"]),
        "verified_demo_trades": report["verified_demo_trades"],
        "output": str(paths["markdown"]),
        "root_leaderboard": str(root_paths["leaderboard"]),
        "root_signals": str(root_paths["signals"]),
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

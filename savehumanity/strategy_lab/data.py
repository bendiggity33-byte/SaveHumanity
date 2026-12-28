"""Point-in-time archive ingestion and price-only signal construction.

Only quotes for resolved tickers are retained.  A resolution's outcome is never
used to construct a signal: it is attached later by the backtest solely for
settlement.  Empty books, crossed books, missing books, ambiguous same-time
quotes, and post-resolution observations are excluded from the price series.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import math
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Iterator

from .specs import StrategySpec, canonical_json


@dataclass(frozen=True)
class Quote:
    ticker: str
    ts: float
    bid: float
    ask: float
    mid: float
    source: str
    channel: str
    status: str
    volume: float | None
    title: str = ""


@dataclass(frozen=True)
class Resolution:
    ticker: str
    detected_at: float
    result: str
    status: str
    source: str
    title: str = ""
    raw: dict[str, Any] | None = None

    @property
    def verification_status(self) -> str:
        return str((self.raw or {}).get("verification_status") or "").lower()

    @property
    def verified(self) -> bool:
        return self.verification_status in {"verified", "verified_exchange"}


@dataclass(frozen=True)
class Feature:
    quote: Quote
    prior_quotes: int
    history_span_seconds: float
    quote_gap_seconds: float | None
    short_delta: float | None
    long_delta: float | None
    short_z: float | None
    reference_age_seconds: float | None


@dataclass(frozen=True)
class Signal:
    spec_id: str
    model: str
    ticker: str
    series_ticker: str
    category: str
    title: str
    ts: float
    side: str
    yes_bid: float
    yes_ask: float
    entry_price: float
    mid: float
    model_prob_yes: float
    estimator_a_yes: float
    estimator_b_yes: float
    model_prob: float
    market_prob: float
    disagreement: float | None
    ev_per_contract: float
    fee_per_contract: float
    model_market_gap: float
    units: float
    contracts: int
    short_delta: float | None
    long_delta: float | None
    short_z: float | None
    history_quotes: int
    history_span_seconds: float
    quote_gap_seconds: float | None
    reference_age_seconds: float | None
    spread: float
    volume: float | None
    source: str
    complement_assumed: bool
    signal_hash: str
    spec_sha256: str

    def audit_payload(self) -> dict[str, Any]:
        """Serializable entry evidence; no resolution outcome is included."""
        return {
            "spec_id": self.spec_id,
            "spec_sha256": self.spec_sha256,
            "model": self.model,
            "ticker": self.ticker,
            "series_ticker": self.series_ticker,
            "category": self.category,
            "title": self.title,
            "ts": self.ts,
            "side": self.side,
            "yes_bid": self.yes_bid,
            "yes_ask": self.yes_ask,
            "entry_price": self.entry_price,
            "mid": self.mid,
            "model_prob_yes": self.model_prob_yes,
            "estimator_a_yes": self.estimator_a_yes,
            "estimator_b_yes": self.estimator_b_yes,
            "model_prob": self.model_prob,
            "market_prob": self.market_prob,
            "disagreement": self.disagreement,
            "ev_per_contract": self.ev_per_contract,
            "fee_per_contract": self.fee_per_contract,
            "model_market_gap": self.model_market_gap,
            "units": self.units,
            "contracts": self.contracts,
            "short_delta": self.short_delta,
            "long_delta": self.long_delta,
            "short_z": self.short_z,
            "history_quotes": self.history_quotes,
            "history_span_seconds": self.history_span_seconds,
            "quote_gap_seconds": self.quote_gap_seconds,
            "reference_age_seconds": self.reference_age_seconds,
            "spread": self.spread,
            "volume": self.volume,
            "source": self.source,
            "complement_assumed": self.complement_assumed,
            "signal_hash": self.signal_hash,
        }


def parse_timestamp(value: Any) -> float | None:
    if value is None or value == "":
        return None
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        number = float(value)
        return number if math.isfinite(number) else None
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


def iso_utc(value: float | None) -> str | None:
    if value is None:
        return None
    return datetime.fromtimestamp(value, timezone.utc).isoformat().replace("+00:00", "Z")


def _float(value: Any) -> float | None:
    if value is None or value == "":
        return None
    try:
        number = float(value)
        return number if math.isfinite(number) else None
    except (TypeError, ValueError):
        return None


def _clamp(value: float) -> float:
    return min(1.0, max(0.0, value))


def file_sha256(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _open_text(path: Path):
    return gzip.open(path, "rt", encoding="utf-8") if path.suffix == ".gz" else path.open(encoding="utf-8")


def load_resolutions(path: str | Path) -> tuple[dict[str, Resolution], dict[str, int]]:
    """Load only explicitly verified YES/NO demo resolutions.

    Raw collector rows are not enough: they need either an exchange
    ``settlement_ts`` plus source URL, or a ``verification_status`` produced by
    the independent verification pass.  detected_at remains the conservative
    resolution-observation cutoff, not a claimed exchange settlement time.
    """
    path = Path(path)
    output: dict[str, Resolution] = {}
    counters = {"rows": 0, "bad_json": 0, "invalid": 0, "duplicates": 0, "unverified": 0}
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            counters["rows"] += 1
            try:
                raw = json.loads(line)
            except json.JSONDecodeError:
                counters["bad_json"] += 1
                continue
            ticker = str(raw.get("ticker") or "")
            result = str(raw.get("result") or raw.get("resolved_yes_no") or "").lower()
            status = str(raw.get("status") or "").lower()
            detected = parse_timestamp(raw.get("detected_at") or raw.get("retrieved_at") or raw.get("ts"))
            source = str(raw.get("source") or "")
            verification_status = str(raw.get("verification_status") or "").lower()
            exchange_verified = bool(
                status in {"finalized", "determined"}
                and raw.get("settlement_ts")
                and str(raw.get("source_url") or "").startswith("https://")
            )
            if (not ticker or result not in {"yes", "no"}
                    or status not in {"finalized", "determined"} or detected is None
                    or not source.startswith("kalshi_demo")):
                counters["invalid"] += 1
                continue
            verification = raw.get("verification")
            verified_with_evidence = (
                verification_status in {"verified", "verified_exchange"}
                and isinstance(verification, dict)
                and str(verification.get("source_url") or "").startswith("https://")
                and parse_timestamp(verification.get("verified_at")) is not None
            )
            if not verified_with_evidence and not exchange_verified:
                counters["unverified"] += 1
                continue
            if exchange_verified and not verification_status:
                raw = {**raw, "verification_status": "verified_exchange"}
            resolution = Resolution(ticker, detected, result, status, source,
                                    str(raw.get("title") or ""), raw)
            if ticker in output:
                counters["duplicates"] += 1
                # Earliest observed resolution is the conservative cutoff.
                if detected < output[ticker].detected_at:
                    output[ticker] = resolution
            else:
                output[ticker] = resolution
    return output, counters


def _quote_from_row(raw: dict[str, Any]) -> Quote | None:
    ticker = str(raw.get("ticker") or "")
    ts = parse_timestamp(raw.get("ts") or raw.get("retrieved_at"))
    channel = str(raw.get("channel") or "poll")
    if not ticker or ts is None:
        return None
    if channel == "ticker":
        bid = _float(raw.get("yes_bid", raw.get("yes_bid_dollars")))
        ask = _float(raw.get("yes_ask", raw.get("yes_ask_dollars")))
        status = "active"
        volume = _float(raw.get("volume_fp", raw.get("volume_24h_fp")))
        title = str(raw.get("title") or "")
    else:
        # REST polls carry explicit dollar-string books.  Finalized rows are
        # resolutions, not active quotes, and are deliberately not imported.
        status = str(raw.get("status") or "active").lower()
        if status != "active":
            return None
        bid = _float(raw.get("yes_bid_dollars", raw.get("yes_bid")))
        ask = _float(raw.get("yes_ask_dollars", raw.get("yes_ask")))
        volume = _float(raw.get("volume_24h_fp", raw.get("volume_fp")))
        title = str(raw.get("title") or "")
    if bid is None or ask is None:
        return None
    # A genuine two-sided book is required.  In particular 0/0 and 0/1 must
    # never become synthetic $0.00 or $0.50 prices.
    if not (0.0 < bid < ask <= 1.0):
        return None
    return Quote(ticker, ts, bid, ask, (bid + ask) / 2.0,
                 str(raw.get("source") or ""), channel, status, volume, title)


def load_quotes(path: str | Path, tickers: Iterable[str]) -> tuple[dict[str, list[Quote]], dict[str, int]]:
    """Stream an archive and retain only usable quotes for selected tickers."""
    path = Path(path)
    wanted = set(tickers)
    grouped: dict[str, dict[float, list[Quote]]] = {ticker: {} for ticker in wanted}
    counters = {
        "rows": 0, "bad_json": 0, "selected_rows": 0, "invalid_or_empty_book": 0,
        "ambiguous_same_timestamp": 0, "duplicate_rows": 0,
    }
    with _open_text(path) as handle:
        for line in handle:
            if not line.strip():
                continue
            counters["rows"] += 1
            try:
                raw = json.loads(line)
            except json.JSONDecodeError:
                counters["bad_json"] += 1
                continue
            ticker = str(raw.get("ticker") or "")
            if ticker not in wanted:
                continue
            counters["selected_rows"] += 1
            quote = _quote_from_row(raw)
            if quote is None:
                counters["invalid_or_empty_book"] += 1
                continue
            grouped[ticker].setdefault(quote.ts, []).append(quote)
    output: dict[str, list[Quote]] = {}
    for ticker, by_time in grouped.items():
        quotes: list[Quote] = []
        for ts, candidates in by_time.items():
            distinct = {(q.bid, q.ask) for q in candidates}
            if len(distinct) != 1:
                counters["ambiguous_same_timestamp"] += 1
                continue
            # Identical quotes are duplicates, not independent observations.
            if len(candidates) > 1:
                counters["duplicate_rows"] += len(candidates) - 1
            quotes.append(sorted(candidates, key=lambda q: (q.source, q.channel))[0])
        output[ticker] = sorted(quotes, key=lambda q: q.ts)
    return output, counters


def build_features(quotes: list[Quote], spec: StrategySpec) -> list[Feature]:
    """Construct features using strictly earlier quotes only.

    The long reference is the latest quote at/before ts-lookback.  If the
    archive has no quote that old, the oldest quote is used only after the
    pre-registered minimum history span; otherwise long_delta is missing and
    the relevant gates fail closed.
    """
    t = spec.thresholds
    features: list[Feature] = []
    for index in range(1, len(quotes)):
        current = quotes[index]
        prior = quotes[:index]
        short_ref = prior[-1]
        target = current.ts - float(t["lookback_seconds"])
        old = [q for q in prior if q.ts <= target]
        if old:
            long_ref = old[-1]
        elif current.ts - prior[0].ts >= float(t["min_history_seconds"]):
            long_ref = prior[0]
        else:
            long_ref = None
        reference_age = current.ts - long_ref.ts if long_ref is not None else None
        if reference_age is not None and reference_age > float(t["max_reference_age_seconds"]):
            long_ref = None
            reference_age = None
        deltas = [prior[i].mid - prior[i - 1].mid for i in range(1, len(prior))]
        short_delta = current.mid - short_ref.mid
        long_delta = current.mid - long_ref.mid if long_ref is not None else None
        short_z: float | None = None
        if len(deltas) >= int(t["min_history_deltas"]):
            mean = sum(deltas) / len(deltas)
            variance = sum((d - mean) ** 2 for d in deltas) / len(deltas)
            sd = math.sqrt(variance)
            if sd <= 1e-12:
                # A zero-variance history has no defined z-score unless the
                # current move is also exactly the historical mean.
                short_z = 0.0 if abs(short_delta - mean) <= 1e-12 else None
            else:
                short_z = (short_delta - mean) / sd
        features.append(Feature(
            current, len(prior), current.ts - prior[0].ts,
            current.ts - short_ref.ts, short_delta, long_delta, short_z, reference_age,
        ))
    return features


def _confidence_units(ev: float, disagreement: float | None, t: dict[str, Any]) -> tuple[float, str]:
    if not math.isfinite(ev) or ev <= 0:
        return 0.0, "None"
    disagreement_value = float("inf") if disagreement is None else disagreement
    if (disagreement_value <= float(t["tier_high_max_disagreement"])
            and ev >= float(t["tier_high_min_ev_usd"])):
        return float(t["tier_high_units"]), "High"
    if (disagreement_value <= float(t["tier_medium_max_disagreement"])
            and ev >= float(t["tier_medium_min_ev_usd"])):
        return float(t["tier_medium_units"]), "Medium"
    return float(t["tier_low_units"]), "Low"


def make_signals(spec: StrategySpec, feature: Feature, resolution: Resolution,
                 category: str) -> list[Signal]:
    """Evaluate both sides using only feature/quote information available now."""
    from .specs import spec_sha256

    q = feature.quote
    t = spec.thresholds
    mid = q.mid
    short_delta = feature.short_delta
    long_delta = feature.long_delta
    if spec.model == "market":
        estimator_a = estimator_b = mid
        model_yes = mid
        disagreement = 0.0
    else:
        sign = 1.0 if spec.model.startswith("momentum") else -1.0
        estimator_a = _clamp(mid + sign * float(t["momentum_beta_short"]) * (short_delta or 0.0))
        estimator_b = _clamp(mid + sign * float(t["momentum_beta_long"]) * (long_delta or 0.0))
        if spec.model.endswith("_short"):
            model_yes = estimator_a
        else:
            model_yes = ((estimator_a + estimator_b) / 2.0
                         if long_delta is not None else estimator_a)
        disagreement = abs(estimator_a - estimator_b) if long_delta is not None else None
    unit_usd = float(t["bankroll_usd"]) * float(t["unit_fraction"])
    output: list[Signal] = []
    for side in ("yes", "no"):
        complement = side == "no"
        entry = 1.0 - q.bid if complement else q.ask
        if not (0.0 < entry < 1.0):
            continue
        model_prob = model_yes if side == "yes" else 1.0 - model_yes
        market_prob = mid if side == "yes" else 1.0 - mid
        fee = float(t["fee_rate"]) * entry * (1.0 - entry)
        ev = model_prob - entry - fee
        # Keep losing candidates in the audit trail.  They receive zero units
        # and zero contracts, so RISK_LIMITS and EXPECTED_VALUE reject them;
        # silently dropping them would make the near-miss ledger incomplete.
        units, _tier = _confidence_units(ev, disagreement, t)
        contracts = min(int(t["max_contracts_per_trade"]),
                        int(math.floor(units * unit_usd / entry))) if units > 0 else 0
        audit = {
            "spec_id": spec.strategy_id,
            "spec_sha256": spec_sha256(spec),
            "model": spec.model,
            "ticker": q.ticker,
            "ts": q.ts,
            "side": side,
            "entry_price": entry,
            "model_prob_yes": model_yes,
            "estimator_a_yes": estimator_a,
            "estimator_b_yes": estimator_b,
            "model_prob": model_prob,
            "market_prob": market_prob,
            "disagreement": disagreement,
            "ev_per_contract": ev,
            "fee_per_contract": fee,
            "units": units,
            "contracts": contracts,
            "short_delta": short_delta,
            "long_delta": long_delta,
            "short_z": feature.short_z,
            "history_quotes": feature.prior_quotes,
            "history_span_seconds": feature.history_span_seconds,
            "quote_gap_seconds": feature.quote_gap_seconds,
            "spread": q.ask - q.bid,
            "volume": q.volume,
            "source": q.source,
            "complement_assumed": complement,
        }
        signal_hash = hashlib.sha256(canonical_json(audit).encode("utf-8")).hexdigest()
        output.append(Signal(
            spec.strategy_id, spec.model, q.ticker, q.ticker.split("-")[0], category,
            resolution.title or q.title, q.ts, side, q.bid, q.ask, entry, mid,
            model_yes, estimator_a, estimator_b, model_prob, market_prob, disagreement,
            ev, fee, abs(model_prob - market_prob), units, contracts,
            short_delta, long_delta, feature.short_z, feature.prior_quotes,
            feature.history_span_seconds, feature.quote_gap_seconds,
            feature.reference_age_seconds, q.ask - q.bid, q.volume, q.source,
            complement, signal_hash, spec_sha256(spec),
        ))
    return output


def signals_for_resolution(spec: StrategySpec, quotes: list[Quote], resolution: Resolution,
                           category: str) -> list[Signal]:
    """Generate entry candidates strictly before a verified resolution.

    Both sides are retained, including zero-unit negative-EV candidates, so
    rejected opportunities remain visible to the gate and near-miss ledgers.
    """
    if not resolution.verified:
        return []
    eligible_quotes = [q for q in quotes if q.ts < resolution.detected_at]
    signals: list[Signal] = []
    for feature in build_features(eligible_quotes, spec):
        signals.extend(make_signals(spec, feature, resolution, category))
    # At one timestamp, rank sides by net EV, then lower price, then YES.  The
    # backtest tries this order and stops at the first eligible position.
    signals.sort(key=lambda s: (s.ts, -s.ev_per_contract, s.entry_price, s.side))
    return signals

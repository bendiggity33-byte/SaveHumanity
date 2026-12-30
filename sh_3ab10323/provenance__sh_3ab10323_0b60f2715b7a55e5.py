"""Provenance and defensive payload parsing for the isolated research pack.

This module deliberately has no network or trading code.  A value is never
promoted to an official input because a URL *looks* official: the exact HTTPS
host, payload digest, explicit payload-verification marker, retrieval timestamp,
and source tier are all checked.
Tier B (for example ESPN) is useful for labelled research but can never be
used to settle a bet or pass the official-provenance hard gate.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Iterable
from urllib.parse import urlsplit


class ProvenanceError(ValueError):
    """Raised when a source or payload cannot be verified."""


TIER_A = "A"
TIER_B = "B"
TIER_C = "C"
TIER_SYNTHETIC = "SYNTHETIC"
TIERS = {TIER_A, TIER_B, TIER_C, TIER_SYNTHETIC}
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")

# Exact hosts are intentional.  Do not replace these with substring checks:
# demo-api.kalshi.co.evil.invalid and similar lookalikes must fail closed.
OFFICIAL_HOSTS = frozenset({
    "stats.nba.com", "cdn.nba.com", "official.nba.com", "www.nba.com", "ak-static.cms.nba.com",
    "operations.nfl.com", "www.nfl.com", "www.ncaa.com", "stats.ncaa.org", "www.ncaa.org", "api.weather.gov",
    "www.weather.gov", "weather.gov",
})
RESEARCH_HOSTS = frozenset({
    "site.api.espn.com", "site.web.api.espn.com", "api.nflverse.com",
    "raw.githubusercontent.com", "news.google.com",
})
ALL_KNOWN_HOSTS = OFFICIAL_HOSTS | RESEARCH_HOSTS


def canonical_json(value: Any) -> bytes:
    """Deterministic bytes used for hashes (never for displaying secrets)."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")


def sha256_bytes(payload: bytes) -> str:
    if not isinstance(payload, (bytes, bytearray)):
        raise TypeError("payload must be bytes")
    return hashlib.sha256(bytes(payload)).hexdigest()


def _parse_time(value: str | datetime | None) -> datetime:
    if value is None:
        return datetime.now(timezone.utc)
    if isinstance(value, datetime):
        dt = value
    else:
        text = str(value).strip()
        if text.endswith("Z"):
            text = text[:-1] + "+00:00"
        try:
            dt = datetime.fromisoformat(text)
        except ValueError as exc:
            raise ProvenanceError(f"invalid retrieval timestamp: {value!r}") from exc
    if dt.tzinfo is None:
        # Naive timestamps are accepted only when explicitly interpreted as UTC;
        # no local-timezone ambiguity is allowed in an audit record.
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def utc_iso(value: str | datetime | None = None) -> str:
    return _parse_time(value).isoformat().replace("+00:00", "Z")


def age_hours(retrieved_at: str | datetime, *, now: str | datetime | None = None) -> float:
    """Return age in hours; future timestamps remain negative and fail gates."""
    return (_parse_time(now) - _parse_time(retrieved_at)).total_seconds() / 3600.0


def validate_source_url(url: str, *, allowed_hosts: Iterable[str] | None = None) -> str:
    """Validate an exact HTTPS source URL and return its normalized form.

    Userinfo, non-HTTPS schemes, nonstandard ports, lookalike hosts, and
    credential-bearing query parameters are rejected.  Query strings used by
    ordinary public endpoints remain supported.
    """
    if not isinstance(url, str) or not url.strip():
        raise ProvenanceError("source URL is empty")
    text = url.strip()
    try:
        parsed = urlsplit(text)
        port = parsed.port
    except (TypeError, ValueError) as exc:
        raise ProvenanceError("invalid source URL") from exc
    if parsed.scheme.lower() != "https" or not parsed.hostname:
        raise ProvenanceError("only absolute HTTPS source URLs are allowed")
    if parsed.username is not None or parsed.password is not None:
        raise ProvenanceError("source URL must not contain userinfo")
    if port not in (None, 443):
        raise ProvenanceError("source URL must use HTTPS port 443")
    host = parsed.hostname.lower().rstrip(".")
    if allowed_hosts is not None and host not in {str(h).lower().rstrip(".") for h in allowed_hosts}:
        raise ProvenanceError(f"source host is not allowlisted: {host}")
    # A URL is provenance, not a credential channel.  Reject common secret
    # parameter names even if a caller accidentally places one in a query.
    sensitive = {"key", "apikey", "api_key", "token", "access_token", "secret",
                 "password", "passwd", "signature", "private_key"}
    query = parsed.query.lower()
    for part in query.split("&"):
        name = part.split("=", 1)[0]
        if name in sensitive:
            raise ProvenanceError("source URL contains a credential-like parameter")
    if parsed.fragment:
        raise ProvenanceError("source URL fragments are not payload provenance")
    return text


@dataclass(frozen=True)
class SourceRecord:
    """Sanitized provenance metadata; raw payloads are never embedded here."""

    source: str
    source_url: str
    retrieved_at: str
    payload_sha256: str
    tier: str
    payload_bytes: int
    synthetic: bool = False
    payload_verified: bool = False

    def __post_init__(self) -> None:
        if self.tier not in TIERS:
            raise ProvenanceError(f"unknown source tier: {self.tier}")
        if not isinstance(self.synthetic, bool) or not isinstance(self.payload_verified, bool):
            raise ProvenanceError("synthetic and payload_verified must be Boolean")
        if not SHA256_RE.fullmatch(self.payload_sha256 or ""):
            raise ProvenanceError("payload SHA-256 must be 64 lowercase hex characters")
        if not isinstance(self.payload_bytes, int) or isinstance(self.payload_bytes, bool) or self.payload_bytes < 0:
            raise ProvenanceError("payload byte count must be a non-negative integer")
        if self.payload_verified and self.payload_bytes == 0:
            raise ProvenanceError("a verified payload cannot be empty")
        if self.synthetic and self.tier != TIER_SYNTHETIC:
            raise ProvenanceError("synthetic records must use the SYNTHETIC tier")
        if self.tier == TIER_SYNTHETIC and not self.synthetic:
            raise ProvenanceError("SYNTHETIC tier requires synthetic=true")
        if self.tier != TIER_SYNTHETIC and self.synthetic:
            raise ProvenanceError("synthetic records must use the SYNTHETIC tier")
        url = validate_source_url(self.source_url)
        host = (urlsplit(url).hostname or "").lower().rstrip(".")
        if self.tier == TIER_A and host not in OFFICIAL_HOSTS:
            raise ProvenanceError(
                f"Tier-A official provenance requires an allowlisted official host, not {host}"
            )
        _parse_time(self.retrieved_at)

    @property
    def official(self) -> bool:
        return self.tier == TIER_A and not self.synthetic and self.payload_verified

    def to_dict(self) -> dict:
        return {
            "source": self.source,
            "source_url": self.source_url,
            "retrieved_at": self.retrieved_at,
            "payload_sha256": self.payload_sha256,
            "tier": self.tier,
            "payload_bytes": self.payload_bytes,
            "synthetic": self.synthetic,
            "payload_verified": self.payload_verified,
            "official": self.official,
        }

    @classmethod
    def from_payload(
        cls,
        *,
        source: str,
        source_url: str,
        payload: bytes,
        tier: str,
        retrieved_at: str | datetime | None = None,
        allowed_hosts: Iterable[str] | None = None,
        synthetic: bool = False,
    ) -> "SourceRecord":
        if not source or not str(source).strip():
            raise ProvenanceError("source name is required")
        if not payload:
            raise ProvenanceError("cannot create provenance for an empty payload")
        url = validate_source_url(source_url, allowed_hosts=allowed_hosts)
        if tier not in TIERS:
            raise ProvenanceError(f"unknown source tier: {tier}")
        if synthetic and tier != TIER_SYNTHETIC:
            raise ProvenanceError("synthetic payloads must be labelled SYNTHETIC")
        return cls(
            source=str(source), source_url=url, retrieved_at=utc_iso(retrieved_at),
            payload_sha256=sha256_bytes(payload), tier=tier,
            payload_bytes=len(payload), synthetic=synthetic, payload_verified=True,
        )

    def verify(self, payload: bytes | None = None, *, now: str | datetime | None = None,
               max_future_skew_s: float = 300.0) -> dict:
        """Verify metadata and, when supplied, the exact payload bytes."""
        if payload is not None and sha256_bytes(payload) != self.payload_sha256:
            raise ProvenanceError("payload digest does not match provenance")
        if payload is not None and len(payload) != self.payload_bytes:
            raise ProvenanceError("payload length does not match provenance")
        age = age_hours(self.retrieved_at, now=now)
        if age < 0 and -age * 3600 > max_future_skew_s:
            raise ProvenanceError("retrieval timestamp is too far in the future")
        return {"ok": True, "official": self.official, "age_hours": age,
                "payload_sha256": self.payload_sha256}


def record_from_json_file(
    path: str,
    *,
    source: str,
    source_url: str,
    tier: str,
    retrieved_at: str | datetime | None = None,
    allowed_hosts: Iterable[str] | None = None,
    synthetic: bool = False,
) -> tuple[dict, SourceRecord]:
    """Read and hash a JSON file without changing it."""
    with open(path, "rb") as handle:
        payload = handle.read()
    record = SourceRecord.from_payload(
        source=source, source_url=source_url, payload=payload, tier=tier,
        retrieved_at=retrieved_at, allowed_hosts=allowed_hosts, synthetic=synthetic,
    )
    try:
        value = json.loads(payload.decode("utf-8"))
    except Exception as exc:
        raise ProvenanceError("payload is not valid UTF-8 JSON") from exc
    return value, record


def _number(value: Any) -> float | int | None:
    if value is None or value == "":
        return None
    if isinstance(value, bool):
        return None
    try:
        number = float(str(value).replace(",", ""))
    except (TypeError, ValueError):
        return None
    if not math.isfinite(number):
        return None
    return int(number) if number.is_integer() else number


def _team_side(competitor: dict) -> tuple[str | None, str | None, float | int | None, list]:
    team = competitor.get("team") or {}
    if not isinstance(team, dict):
        team = {}
    name = team.get("displayName") or team.get("shortDisplayName") or team.get("name")
    abbr = team.get("abbreviation") or team.get("abbrev") or team.get("code")
    score = _number(competitor.get("score"))
    lines = competitor.get("linescores") or []
    if not isinstance(lines, (list, tuple)):
        lines = []
    values = [_number(item.get("value")) if isinstance(item, dict) else _number(item)
              for item in lines]
    return name, (str(abbr).upper() if abbr else None), score, values


def parse_espn_scoreboard(
    payload: dict,
    *,
    league: str,
    source: SourceRecord,
    retrieval_tier: str = TIER_B,
) -> list[dict]:
    """Parse one row per ESPN event without inventing missing values.

    ESPN is Tier B by default.  A completed flag plus internally consistent
    scoring can produce a *candidate* final, but ``verified_final`` remains
    false for Tier B and for every payload without complete scoring detail.
    """
    if not isinstance(payload, dict) or not isinstance(payload.get("events"), list):
        return []
    if source.tier not in (TIER_A, TIER_B, TIER_C, TIER_SYNTHETIC):
        raise ProvenanceError("invalid source tier")
    rows: list[dict] = []
    for event in payload.get("events") or []:
        if not isinstance(event, dict) or event.get("id") in (None, ""):
            continue
        competitions = event.get("competitions") or []
        if not isinstance(competitions, (list, tuple)):
            continue
        comp = competitions[0] if competitions and isinstance(competitions[0], dict) else {}
        raw_status = comp.get("status") or event.get("status") or {}
        if not isinstance(raw_status, dict):
            raw_status = {}
        status_type = raw_status.get("type") or {}
        if not isinstance(status_type, dict):
            status_type = {}
        status_name = str(status_type.get("name") or status_type.get("shortDetail") or "").upper()
        completed = bool(status_type.get("completed")) or status_name in {
            "STATUS_FINAL", "STATUS_END", "STATUS_FINAL_POSTPONED", "STATUS_END_OF_GAME",
        }
        # A postponed/cancelled game is not a played final even if a provider
        # reuses a final-like status label.
        if any(word in status_name for word in ("POSTPONED", "CANCELLED", "CANCELED")):
            completed = False
        sides: dict[str, dict] = {}
        for competitor in comp.get("competitors") or []:
            if not isinstance(competitor, dict):
                continue
            side = competitor.get("homeAway")
            if side not in ("home", "away") or side in sides:
                continue
            name, abbr, score, lines = _team_side(competitor)
            sides[side] = {"team": name, "abbr": abbr, "score": score, "lines": lines}
        if set(sides) != {"home", "away"}:
            continue
        home, away = sides["home"], sides["away"]
        home_lines, away_lines = home["lines"], away["lines"]
        quarter_values = home_lines[:4] + away_lines[:4]
        all_lines = home_lines + away_lines
        scoring_complete = (
            home["score"] is not None and away["score"] is not None
            and len(home_lines) >= 4 and len(away_lines) >= 4
            and all(v is not None for v in quarter_values)
        )
        consistent = bool(
            scoring_complete
            and all(v is not None for v in all_lines)
            and sum(v for v in home_lines if v is not None) == home["score"]
            and sum(v for v in away_lines if v is not None) == away["score"]
        )
        # Tier B is never settlement-verified, even with a consistent box score.
        verified = bool(source.official and source.payload_verified and completed and consistent)
        date = str(event.get("date") or comp.get("date") or "")[:10]
        rows.append({
            "game_id": f"{league}-{event['id']}", "league": league, "date": date,
            "home_team": home["team"], "away_team": away["team"],
            "home_abbr": home["abbr"], "away_abbr": away["abbr"],
            "home_score": home["score"], "away_score": away["score"],
            "q1_home": home_lines[0] if len(home_lines) > 0 else None,
            "q2_home": home_lines[1] if len(home_lines) > 1 else None,
            "q3_home": home_lines[2] if len(home_lines) > 2 else None,
            "q4_home": home_lines[3] if len(home_lines) > 3 else None,
            "q1_away": away_lines[0] if len(away_lines) > 0 else None,
            "q2_away": away_lines[1] if len(away_lines) > 1 else None,
            "q3_away": away_lines[2] if len(away_lines) > 2 else None,
            "q4_away": away_lines[3] if len(away_lines) > 3 else None,
            "status": "final" if completed else ("in_progress" if status_name else "scheduled"),
            "completed": completed, "quarter_consistent": consistent,
            "verified_final": verified, "source_tier": source.tier,
            "source": source.source, "source_url": source.source_url,
            "retrieved_at": source.retrieved_at, "payload_sha256": source.payload_sha256,
            "payload_verified": source.payload_verified,
            "provenance": source.to_dict(),
            "verification_note": (
                "official Tier-A final with complete internally consistent scoring"
                if verified else
                "not settlement-verified: Tier-B source, incomplete status, or missing/inconsistent scoring"
            ),
        })
    return rows


def require_official_final(game: dict, *, source: SourceRecord | None = None) -> bool:
    """Return True only for a complete, internally consistent Tier-A final."""
    if not game.get("verified_final") or game.get("status") != "final":
        return False
    if source is not None and not source.official:
        return False
    if source is None and game.get("source_tier") != TIER_A:
        return False
    if source is not None and game.get("source_tier", TIER_A) != TIER_A:
        return False
    if not game.get("payload_sha256") or not game.get("source_url"):
        return False
    if game.get("payload_verified") not in (True, 1):
        return False
    if not SHA256_RE.fullmatch(str(game["payload_sha256"])):
        return False
    if source is not None and (
        game["payload_sha256"] != source.payload_sha256
        or game["source_url"] != source.source_url
    ):
        return False
    try:
        validate_source_url(game["source_url"], allowed_hosts=OFFICIAL_HOSTS)
    except ProvenanceError:
        return False
    try:
        hs, as_ = float(game["home_score"]), float(game["away_score"])
        home_q = [float(game[f"q{i}_home"]) for i in range(1, 5)]
        away_q = [float(game[f"q{i}_away"]) for i in range(1, 5)]
    except (KeyError, TypeError, ValueError):
        return False
    if not all(math.isfinite(v) for v in [hs, as_] + home_q + away_q):
        return False
    # The canonical result schema stores four quarters.  If overtime values are
    # supplied separately, include them in the consistency check.
    home_ot = [_number(game.get("ot_home"))] if game.get("ot_home") is not None else []
    away_ot = [_number(game.get("ot_away"))] if game.get("ot_away") is not None else []
    if any(v is None for v in home_ot + away_ot):
        return False
    return sum(home_q + home_ot) == hs and sum(away_q + away_ot) == as_


def diff_status_maps(old: dict[str, str], new: dict[str, str]) -> list[dict]:
    """Diff explicit injury statuses; unknown/missing statuses stay unknown."""
    allowed = {"OUT", "DOUBTFUL", "QUESTIONABLE", "PROBABLE", "AVAILABLE", "ACTIVE"}
    old = {str(k): str(v).upper() for k, v in old.items() if str(v).upper() in allowed}
    new = {str(k): str(v).upper() for k, v in new.items() if str(v).upper() in allowed}
    return [
        {"player": player, "from_status": old.get(player), "to_status": new.get(player)}
        for player in sorted(set(old) | set(new)) if old.get(player) != new.get(player)
    ]

"""Strategy preregistration: freeze signal, thresholds, universe and the
exact settlement rule BEFORE the first bet. The frozen file's SHA-256 is
the strategy identity; any later edit creates a NEW strategy version and
must be re-registered (old bets keep referencing the old hash).
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from .canonical import sha256_obj
from .timeutil import now_iso


@dataclass
class StrategyPrereg:
    strategy_id: str
    version: int
    hypothesis: str
    signal_definition: str
    universe: str
    settlement_rule: str
    entry_thresholds: dict
    exit_rule: str
    leagues_or_categories: list[str]
    frozen_at: str = ""
    prereg_sha256: str = ""

    def payload(self) -> dict:
        return {
            "strategy_id": self.strategy_id, "version": self.version,
            "hypothesis": self.hypothesis, "signal_definition": self.signal_definition,
            "universe": self.universe, "settlement_rule": self.settlement_rule,
            "entry_thresholds": self.entry_thresholds, "exit_rule": self.exit_rule,
            "leagues_or_categories": self.leagues_or_categories,
        }

    def freeze(self, at: str | None = None) -> "StrategyPrereg":
        self.frozen_at = at or now_iso()
        doc = self.payload() | {"frozen_at": self.frozen_at}
        self.prereg_sha256 = sha256_obj(doc)
        return self

    def verify(self) -> bool:
        doc = self.payload() | {"frozen_at": self.frozen_at}
        return self.prereg_sha256 == sha256_obj(doc)

    def to_dict(self) -> dict:
        return self.payload() | {"frozen_at": self.frozen_at, "prereg_sha256": self.prereg_sha256}

    @classmethod
    def from_dict(cls, d: dict) -> "StrategyPrereg":
        s = cls(strategy_id=d["strategy_id"], version=int(d["version"]),
                hypothesis=d["hypothesis"], signal_definition=d["signal_definition"],
                universe=d["universe"], settlement_rule=d["settlement_rule"],
                entry_thresholds=dict(d.get("entry_thresholds", {})), exit_rule=d["exit_rule"],
                leagues_or_categories=list(d.get("leagues_or_categories", [])),
                frozen_at=d.get("frozen_at", ""), prereg_sha256=d.get("prereg_sha256", ""))
        return s

    def save(self, path: Path) -> Path:
        if not self.frozen_at:
            self.freeze()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.to_dict(), indent=2, sort_keys=True) + "\n", encoding="utf-8")
        return path


def load_prereg(path: Path) -> StrategyPrereg:
    doc = json.loads(path.read_text(encoding="utf-8"))
    s = StrategyPrereg.from_dict(doc)
    if not s.verify():
        raise ValueError(f"Preregistration hash mismatch for {path}: file was edited after freezing.")
    return s


def load_registry(directory: Path) -> dict[str, StrategyPrereg]:
    out: dict[str, StrategyPrereg] = {}
    for p in sorted(directory.glob("*.json")):
        s = load_prereg(p)
        out[f"{s.strategy_id}@v{s.version}"] = s
    return out

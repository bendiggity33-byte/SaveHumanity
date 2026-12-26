"""Build the sh_9ff923da Tier-B evidence pack outputs.

Run:  python3 sh_9ff923da/src/run_evidence.py

Steps:
  1. Parse the verbatim captured fixtures (gold parser tests on real data).
  2. Cross-validate parser output against the recorded corpus JSONs.
  3. Run the agreement analyzer over the full 5-day corpus (43 games).
  4. Write sh_9ff923da/data/agreement/agreement-report.json (hash-suffixed
     by the caller convention; this script writes the plain name first).

No network access is required: everything runs on captured evidence.
"""

import json
import sys
from pathlib import Path

PACK = Path(__file__).resolve().parents[1]
SRC = PACK / "src"
FIX = PACK / "data" / "fixtures"
OUT = PACK / "data" / "agreement"
sys.path.insert(0, str(SRC))

from agreement import compare_sources, games_from_corpus_json  # noqa: E402
from br_text import parse_br_day_text  # noqa: E402
from canonical import Game  # noqa: E402
from espn_json import parse_espn_scoreboard_json  # noqa: E402
from espn_text import parse_espn_scoreboard_text  # noqa: E402


def _glob_one(pattern: str) -> Path:
    matches = sorted(FIX.glob(pattern))
    if len(matches) != 1:
        raise SystemExit("expected exactly one fixture matching %r, found %d"
                         % (pattern, len(matches)))
    return matches[0]


def games_to_dicts(games):
    return [g.to_dict() for g in games]


def main() -> int:
    report: dict = {}

    # ---- 1. Gold parser runs on verbatim captures -------------------------
    espn_day = parse_espn_scoreboard_text(
        _glob_one("espn-day-20261222*.md").read_text(encoding="utf-8"))
    espn_ot = parse_espn_scoreboard_text(
        _glob_one("espn-day-20261223-ot-excerpt*.md").read_text(encoding="utf-8"))
    br_day = parse_br_day_text(
        _glob_one("br-day-20261222*.md").read_text(encoding="utf-8"))
    with open(_glob_one("espn-json-event-20261225-sas-nyk*.json"), encoding="utf-8") as fh:
        espn_json_games = parse_espn_scoreboard_json(json.load(fh))

    report["gold_parser_runs"] = {
        "espn_text_day_20261222": {"games": len(espn_day)},
        "espn_text_ot_excerpt_20261223": {"games": len(espn_ot)},
        "br_text_day_20261222": {"games": len(br_day)},
        "espn_json_event_20261225_sas_nyk": {"games": len(espn_json_games)},
    }

    # ---- 2. Cross-validate parsers vs recorded corpus ---------------------
    espn_corpus = json.loads(_glob_one("espn-finals-corpus*.json").read_text(encoding="utf-8"))
    br_corpus = json.loads(_glob_one("br-finals-corpus*.json").read_text(encoding="utf-8"))
    espn_games = games_from_corpus_json(espn_corpus, "espn-corpus")
    br_games = games_from_corpus_json(br_corpus, "br-corpus")

    def corpus_subset(games, date):
        return {g.key(): g for g in games if g.date == date}

    def _strip_source(g):
        d = g.to_dict()
        d.pop("source", None)
        return d

    checks = []

    espn_day_map = {g.key(): g for g in espn_day}
    for key, g in corpus_subset(espn_games, "2026-12-22").items():
        parsed = espn_day_map.get(key)
        checks.append(("espn_text_day==corpus", key,
                       parsed is not None and _strip_source(parsed) == _strip_source(g)))

    ot_map = {g.key(): g for g in espn_ot}
    for key, g in corpus_subset(espn_games, "2026-12-23").items():
        if key in (("2026-12-23", "POR", "BOS"), ("2026-12-23", "SAS", "BRK")):
            parsed = ot_map.get(key)
            checks.append(("espn_text_ot==corpus", key,
                           parsed is not None and _strip_source(parsed) == _strip_source(g)))

    br_day_map = {g.key(): g for g in br_day}
    for key, g in corpus_subset(br_games, "2026-12-22").items():
        parsed = br_day_map.get(key)
        checks.append(("br_text_day==corpus", key,
                       parsed is not None and _strip_source(parsed) == _strip_source(g)))

    sas_nyk = espn_json_games[0]
    corpus_sas = corpus_subset(espn_games, "2026-12-25")[("2026-12-25", "SAS", "NYK")]
    checks.append(("espn_json==corpus", corpus_sas.key(),
                   _strip_source(sas_nyk) == _strip_source(corpus_sas)))

    failures = [c for c in checks if not c[2]]
    report["parser_cross_validation"] = {
        "checks": len(checks), "failures": [str(f) for f in failures]}
    if failures:
        print("CROSS-VALIDATION FAILURES:")
        for f in failures:
            print("  ", f)
        return 1

    # ---- 3. Full-corpus agreement analysis ---------------------------------
    result = compare_sources(espn_games, br_games, "espn", "br")
    result["corpus_window"] = {
        "dates": ["2026-12-20", "2026-12-21", "2026-12-22", "2026-12-23", "2026-12-25"],
        "espn_capture": espn_corpus["captured_utc"],
        "br_capture": br_corpus["captured_utc"],
    }
    report["agreement"] = result

    # ---- 4. Write outputs ---------------------------------------------------
    OUT.mkdir(parents=True, exist_ok=True)
    import hashlib
    blob = json.dumps(report, indent=2, sort_keys=False) + "\n"
    out_path = OUT / ("agreement-report__%s.json"
                      % hashlib.sha256(blob.encode("utf-8")).hexdigest()[:12])
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(blob)
    # Remove a stale unsuffixed report from older runs, if present.
    stale = OUT / "agreement-report.json"
    if stale.exists():
        stale.unlink()

    a = result
    print("Corpus: %d ESPN games, %d BR games, %d matched" %
          (a["games_espn"], a["games_br"], a["games_matched"]))
    print("Finals: %d compared, %d mismatches, agreement %.4f" %
          (a["finals_compared"], len(a["finals_mismatches"]),
           a["finals_agreement_rate"]))
    print("Winners: %d compared, %d mismatches, agreement %.4f" %
          (a["winner_compared"], len(a["winner_mismatches"]),
           a["winner_agreement_rate"]))
    print("Quarters: %d compared, %d mismatches" %
          (a["quarters_compared"], len(a["quarter_mismatches"])))
    print("ESPN internal quarter-sum integrity: %d checked, %d failures" %
          (a["internal_integrity_espn"]["checked"],
           len(a["internal_integrity_espn"]["failures"])))
    print("BR internal quarter-sum integrity: %d checked, %d failures" %
          (a["internal_integrity_br"]["checked"],
           len(a["internal_integrity_br"]["failures"])))
    print("Report written: %s" % out_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

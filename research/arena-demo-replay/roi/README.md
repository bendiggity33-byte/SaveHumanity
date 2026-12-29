# Reproducible ROI analysis

This directory contains an **offline, read-only** view of the frozen research artifacts.
It does not authenticate, collect data, run a simulation, place an order, or create a
verified DEMO trade.

## Reproduce

From the repository root:

```bash
python3 -m sh_4262360a.roi_analysis \
  --output-dir research/arena-demo-replay/roi
```

The command writes:

- `leaderboard.json`: canonical strategy metrics, rankings, trade-level execution fields,
  source/record/strategy hashes, and the complete artifact inventory.
- `leaderboard.md`: the detailed human-readable report.
- `manifest.json`: input fingerprints, source review, gate-ablation summary, and order/fill counts.
- Repository-root `ROI_LEADERBOARD.md` and `ROI_BY_SIGNAL.md`: concise tables for discovery.

Use `--input PATH` more than once to select other frozen result files/directories, and
`--as-of-date YYYY-MM-DD` to change only the source timestamp review reference. The
`--gate-ablation` option summarizes an existing JSON artifact; it never executes it.

## Ranking and settlement rules

ROI is recomputed as `sum(settled PnL) / sum(positive settled stake) * 100`.
Rejected counterfactuals, open trades, non-positive/missing stakes, malformed PnL,
unverified settlements, and chronology failures do not enter ROI. A ledger supplied in a
result artifact is independently hash-verified and must contain one matching settlement
for the pick. Legacy synthetic fixtures without a chain require an explicit synthetic
settlement source, pick hash, and pre-tip publication flag; their `final_at` fallback is
only a mechanism-test convention. Official and verified-demo settlements fail closed
without explicit proof.

An ROI rank requires at least five eligible settled trades. Smaller samples retain
 descriptive metrics but are unranked. The ranking scopes are separate:

1. `kalshi_demo_archive` — archived DEMO quotes with paper-only official-final settlement.
2. `official_verified` / `paper` — official or generic paper records.
3. `synthetic_fixture` — synthetic paper mechanism tests only.
4. `verified_demo` — explicit verified DEMO fills with official settlement evidence.

No composite score is calculated. Missing exit prices, exit times, categories, and market
types remain null/`not_supplied`; they are never inferred from tickers.

## Current review flags

- The archived replay has 34 evaluations per frozen strategy and zero BET/settled/verified-demo trades;
  its strategies are therefore unranked for ROI.
- The legacy synthetic artifact has 44 eligible synthetic paper settlements and negative ROI;
  it is not current market or verified-demo evidence. Its forward-dated source timestamps are flagged.
- The existing gate-ablation artifact is `INSUFFICIENT_SAMPLE`: 177 records, zero settled picks
  with verified outcomes, and 100 required before conclusions. No new ablation was run.
- The older `research/arena-demo-replay/leaderboard.md` is preserved unchanged as historical
  evidence. Its zero-trade rank assignment is a known defect; future replay output uses the
  fail-closed ranking logic, and this directory is the corrected ROI view.

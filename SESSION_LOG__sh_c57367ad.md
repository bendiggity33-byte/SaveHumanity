# Session log — sh_c57367ad (branch arena/c57367ad-savehumanity, from 9be0c008)

## Claim
- Issue #128 opened with `status:in-progress`; scope recorded in PROJECT_BOARD.md.
- Canonical modules (gates/staking/estimators/simulation/config/kalshi_client/signing) reused read-only.

## Verified this session
- Sandbox egress: github 200; Kalshi demo + ESPN unreachable (000) — logged; live path = GitHub Actions with secrets.
- Full pre-existing test suite passed before changes (dots only, `-q`); new session tests: 12 passed.
- Engine run: archive 240,284 rows / 7,825 tickers with usable prices / 13,053 sharp moves >=$0.10.
- Calibration join: 39/66 resolutions; most last-prices in 0.0-0.1 bucket resolved NO (consistent).
- Walk-forward replays (per-ticker cap 10): momentum h5 mean PnL/contract -$0.160 (n=8,145);
  reversion h5 +$0.134 (n=8,145); quoted variants n=39 (reversion +$0.078, momentum -$0.098).
  Raw results are contaminated by $0.50 quote resets — flagged, quote-filter variant implemented.
- Copula parlay bug found & fixed: inverted hit condition gave 0.057 vs naive 0.095; fixed -> 0.121.
  Regression test added.
- Sports seed slate: 4 moneyline projections evaluated (A/B disagreement headline);
  all NO_TRADE because synthetic-seed provenance hard gate fails by design. Correct behavior.
- Ledger chain verified (entries appended across runs, verify() ok).

## Irregularities / flagged
- No Kalshi demo credentials in sandbox -> PAPER mode only; nothing relabeled as placed.
- ~4,777 archive rows lack usable YES price (counted, skipped, never fabricated).
- See docs/sh_c57367ad_LIMITATIONS_AND_FLAGGED_REVIEW.md.

## Next (Actions, post-merge, needs owner secrets)
1. First signed read-only auth check; then live gated demo cycle populates real edge/disagreement/luck/rest/injury contexts.
2. Re-run replays out-of-sample on accumulated archive; recalibrate copula rho on official player logs.
3. Verify demo fee schedule against account statements before High-tier stakes.

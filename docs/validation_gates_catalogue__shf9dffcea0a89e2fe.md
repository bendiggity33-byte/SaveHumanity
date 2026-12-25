# Validation Gates Catalogue — ten gates per event

Implementation: `src/gates__sh95949396a3ae20e8.py` · Rule: **≥75% of applicable
gates PASS and zero hard-veto failures ⇒ TRADE** (otherwise NO_TRADE, logged
with full reasoning). Missing input ⇒ `NA` (excluded from denominator, never a
silent PASS) — except G09 where unknown = FAIL.

| # | Gate | Pass condition (default, preregistered per strategy) | Hard veto |
|---|------|--------------------------------------------------------|-----------|
| G01 | Freshness & provenance | data age ≤6h **and** source official | ✅ |
| G02 | Price & liquidity | two-sided price, spread ≤$0.10, volume or OI >0 | ✅ |
| G03 | Net edge after fees | EV/contract ≥ $0.03 (≈MIN_EDGE) | |
| G04 | Estimator agreement | \|pA−pB\| ≤ 0.15 | |
| G05 | OOS strategy precision | walk-forward precision ≥ breakeven (n≥20 else NA) | |
| G06 | Luck inside noise band | \|luck z\| ≤ 1.96 for backed team | |
| G07 | Rest/travel/injury | no B2B disadvantage; star-out impact ≤0.35 | |
| G08 | Market-prior sanity | \|model − market\| ≤ 0.20 (closing-line anchored blend) | |
| G09 | Duplicate/exposure/safety | not duplicate, demo-only, kill-switch off, exposure ≤ cap | ✅ |
| G10 | Simulation sample & calibration | n_sim ≥10,000 and OOS log-loss ≤ baseline | |

## Category variants (same 10 slots, evidence differs)
- **Sports full-game:** G06 luck z, G07 rest/B2B/travel/injury minutes impact.
- **Player props:** G04 compares normal-model P vs empirical last-10 hit rate;
  G10 uses prop OOS log-loss.
- **Weather:** G01 requires forecast revision timestamp <6h; G04 compares NWS
  distribution P vs an independent model source; settlement classifier must
  match Kalshi `rules_primary` exactly.
- **Crypto/finance/perps/econ/politics:** G07 becomes scheduled-release /
  session / expiry-proximity risk; G08 gap limit tightens near settlement.
- **Parlays:** G04 = copula vs naive price divergence within tolerance; rho must
  be measured (or explicitly flagged unmeasured shrinkage).

## Worked example (verified live data, 2026-12-25)
`KXNBAGAME-26DEC29MILOKC-OKC`: G01 PASS, G02 **FAIL (hard veto — $0.00/$0.00, no
book, zero volume/OI)**, G09 PASS, G10 PASS ⇒ 3/4 applicable = 75.0% **but
NO_TRADE** because a hard veto failed. This is the system working as designed:
75% never overrides a hard veto.

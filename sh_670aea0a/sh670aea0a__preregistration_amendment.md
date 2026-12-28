# Pre-registration amendment — SH-STRAT-007-a1guarded-1unit-exit-v3

Frozen by session `arena/670aea0a-savehumanity` on 2026-12-28, **before** any bet
under this amendment. Strategy IDs SH-STRAT-001…006 already exist in
`data/savehumanity.db:preregistrations`; this amendment creates no DB row from
this sandbox (read-only session) — the integration agent freezes it via
`savehumanity.ledger.freeze_preregistration` before first use.

Freeze hash (SHA-256 of this file with the hash value replaced by `c48f9e3b8d2147b9cddec2fdd1dbee1abca6e582d601fba1e3260f049d573406`):
`PENDING`

## Signal
Market-slate neutral full-game moneyline (canonical
`savehumanity.validation.evaluate_market_gates`): two complementary legs from
one event batch, future close, executable ask pricing.

## Universe
NBA, NFL, NCAA college football, NCAA men's/women's basketball full-game
moneyline markets only. Player props require verified player game logs
(open question Q3) and are out of scope until then. Weather requires the
ticker->station mapping (Q4) and is out of scope until then.

## Gates (10 weighted, >=8/10 = 75% required, hard gates must pass)
Canonical market_slate profile: FRESHNESS, PROVENANCE (HARD), EDGE_VS_MARKET,
EDGE_EV, AGREEMENT, SAMPLE_MC, LIQUIDITY, EVENT_INTEGRITY, CONCENTRATION,
RISK_LIMITS (HARD). Rest/travel remains advisory and never changes the
denominator (per config/hafa91b6a7d6__gates.json).

## Amendments vs SH-STRAT-005 v1 (evidence: session payload sh670aea0a)
1. **A1 bet-surface guards (HARD):** entry price >= $0.10 and
   |model_prob - ask| <= 0.20. Rationale: trade #1 (signal 81) entered at
   $0.02 with gap 0.24 and lost -$1.25 on a 1-cent adverse move.
2. **Staking:** standardized 1-unit ladder only (1 unit = 1% bankroll,
   max 1.00/event): High 1.00u (disagreement<=0.03, EV>=$0.05), Medium 0.50u
   (<=0.08, EV>=$0.02), Low 0.25u (EV>0). Fractional Kelly is a logged
   cross-check, never a sizer. Legacy integer ladder is retired for new bets.
3. **Disagreement:** >0.15 caps the tier at Low (current behaviour). Making
   it a hard block is explicitly NOT adopted until Q2/Q6 evidence exists.
4. **Exits:** v3 rules in `savehumanity/exits.py` incl. the penny guard
   (percentage hard stop requires >=$0.05 adverse). Every exit evaluation,
   including HOLD, is logged with reasoning in the hash-chained ledger.

## Settlement rule (exact)
A position settles only when the game final is verified
(`games.verified=1`, official source): YES wins iff the backed team wins.
Until then the position is marked-to-market only; `settled` is never
inferred from price alone. Sealed pick hashes are published to the ledger
before tip and verified after settlement.

## Falsification / review triggers
Re-open this amendment if: (a) verified-final calibration (Q2) shows model
log-loss worse than market on >=100 live games; (b) A1 guards block >25% of
otherwise-passing BET signals over a rolling 200-signal window; (c) demo
order-status reconciliation (Q1) shows resting orders were in fact filled
at different prices. Any threshold change requires a new frozen amendment,
never an in-place edit.

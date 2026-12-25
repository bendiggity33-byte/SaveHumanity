# SCIENTIFIC METHOD — hypothesis, protocol, falsification criteria

## Hypothesis (H1)
Full-game Monte Carlo simulation probabilities (two independent estimators)
disagree with Kalshi market prices systematically enough that **gated,
disagreement-aware 1-unit staking has positive expected value
out-of-sample**, after fees, on NBA / NFL / NCAA football / NCAA M&M/W
basketball full-game and player-prop markets.

Null (H0): simulation probs add no information beyond the market price;
any apparent edge is noise / multiple-testing artifacts / seed leakage.

Sub-hypotheses:
- **H2 (disagreement):** |pA − pB| predicts calibration error; de-staking on
  disagreement improves ROI vs fixed staking.
- **H3 (rho):** same-game parlays priced at the joint simulated probability
  (shared pace factor) beat naive-product pricing out-of-sample.
- **H4 (weather drift):** Kalshi weather contracts under-react to NWS
  forecast revisions (event-study beta < mechanical fair-value beta with a lag).
- **H5 (time):** price errors shrink as seconds_to_close → 0 (convergence),
  and ≥$0.10 jumps cluster on news/revision timestamps.

## Protocol (pre-registered per strategy in `data/strategy_preregistrations/`)
1. Freeze signal, thresholds, universe, settlement rule BEFORE first bet
   (`ledger.freeze_preregistration`); changes require a new strategy_id.
2. Publish every pick hash to the tamper-evident ledger BEFORE tip-off.
3. Simulate with seeded RNG (reproducible); record both estimators and
   their disagreement; blend with market by inverse **out-of-sample**
   log-loss only (never in-sample).
4. Ten validation gates per signal; bet only if ≥75% pass AND hard gates
   (PROVENANCE, RISK_LIMITS) pass. Log every rejection with failing gates.
5. Stake by the 1-unit confidence ladder (1 unit = 1% bankroll, max 5);
   idempotent `client_order_id` prevents duplicates.
6. Settle ONLY from verified official finals (status=final AND verified=1,
   one row per game with quarter scores). Record PnL, ROI, outcome.
7. Score OOS: log-loss/Brier vs market, calibration bins, ROI by category.
   Promotion requires beating market log-loss on ≥30 held-out games;
   below that, thresholds may not be tuned (overfitting guard).
8. Multiple-testing: parlay/prop screens (e.g. 9-of-10 legs) require
   permutation/Bonferroni-style correction before promotion (OPEN_QUESTIONS #11).

## Falsification criteria
- H1 is falsified if, over ≥100 OOS gated bets, mean log-loss ≥ market's
  AND ROI ≤ 0 after fees → strategy demoted, gates re-examined, ideas logged
  in SUGGESTIONS_AND_CHANGES.md as rejected with experiment results.
- H2 falsified if disagreement shows ~0 correlation with calibration error.
- Any ledger-chain break, unverified settlement, or provenance leak halts
  betting for that run (fail-safe, by design).

## Data integrity rules
- No current real-world statistic is asserted without an official-source
  fetch + payload hash in `ingestions`. Synthetic seed data (fictional
  players) is labeled everywhere and can never pass the PROVENANCE gate.
- Kalshi DEMO only. `ALLOW_REAL_MONEY = False` is a hard code guard.
- Every trade carries entry/exit reasoning; every non-trade carries its
  rejection reasoning. Silence is treated as a bug.

## Current status (honest)
Offline seed pipeline runs end-to-end (8 signals, all correctly rejected
on provenance). Live verification path: GitHub Actions auth-check →
daily live pipeline with official stats. Sandbox egress cannot reach
Kalshi/official hosts (see LIMITATIONS.md), so live-path correctness is
established by mock-transport unit tests + Actions runs, never claimed
from the sandbox.

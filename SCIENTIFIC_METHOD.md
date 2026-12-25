# Scientific method — testing the simulation hypothesis

**Hypothesis (H1):** Full-game simulation results (Monte Carlo + ratings) produce
probabilities that deviate from Kalshi prices enough that, after fees and only
through pre-registered validation gates, demo trades earn positive out-of-sample ROI.

## Protocol (frozen before first bet, per strategy)
1. **Pre-register** — `data/strategies/<id>_PREREGISTRATION.json`: signal, thresholds,
   universe, sizing, and the *exact settlement rule*. Write-once; changing terms
   creates a new strategy_id (`savehumanity/preregistration.py` enforces this by hash).
2. **Publish-then-bet** — every approved pick is hashed into the tamper-evident
   ledger (`Store.ledger_append`) *before tip*; settlement entries chain onto it.
   `cli verify-ledger` proves nothing was edited after the fact.
3. **Two independent estimators** — A: net-rating margin + home advantage *pinned* to
   the measured home-win rate (`hca = sd·Φ⁻¹(p_home)`). B: seeded Monte Carlo.
   Headline = **disagreement** |A−B|; blend printed underneath. A single blended
   rating is never the headline.
4. **Market-anchored prior** — final prob blends model with market price weighted by
   inverse measured out-of-sample log-loss (≥20 settled trades, else flagged
   UNCALIBRATED at 50/50).
5. **Ten gates, ≥75% to trade** (8/10 integer gates; G1 freshness, G2 provenance,
   G3 agreement ≤0.20, G4 EV>0, G5 sample size, G6 luck-z in ±2 band, G7 injuries
   accounted, G8 rest/travel computed, G9 liquidity ≤6¢, G10 calibration sanity).
   Rejections are logged with reasoning — they are the control group.
6. **Sizing** — 1 unit = 1% of bankroll; ½-Kelly penalized by disagreement,
   0.25u steps, ≤3u cap. No discretionary stakes.
7. **Settlement** — only from verified official finals (one row/game:
   date, teams, final, quarter scores), never from live partial states.
8. **Analysis loop** — ROI/winner rankings by event type & sport, calibration buckets,
   corr(disagreement, win), corr(edge, win), lessons + standing questions are
   regenerated into the TRADE ANALYSIS report after every slate. Losing ideas are
   removed via `SUGGESTIONS_AND_CHANGES.md` with the test that killed them.

## Falsification criteria
- H1 is **rejected for a strategy** if, after ≥50 settled gated trades, ROI ≤ 0 *and*
  calibration shows systematic overconfidence (|predicted−actual| > 10pp in the
  buckets traded), or corr(edge, outcome) ≤ 0 with n≥100.
- The gate system is **rejected** if rejected candidates (logged) would have earned
  materially higher ROI than accepted ones over ≥100 candidates — i.e. gates select
  backwards.
- Luck guard: any team with |luck z| > 2 is excluded from leaning (Pythagorean
  regression), regardless of sim output.

## Data provenance rules
Every input carries source URL + fetched_at + sha256. ESPN (league data partner) and
league/NWS sources are tier-A; Basketball-Reference is tier-B secondary archive.
Gate G2 refuses unsourced inputs. Seed fixtures exist only for offline pipeline
verification and are labeled `SEED_FIXTURE_SYNTHETIC` everywhere they touch.

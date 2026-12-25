# 03 — Trade analysis & strategy development loop

**The ea3c7a92 tree's living report is `reports/TRADE_ANALYSIS_STRATEGY_RESEARCH__ea3c7a92.md`** (suffixed since the PR#13 integration merge so it never overwrites main's canonical `reports/TRADE_ANALYSIS_STRATEGY_RESEARCH.md`)
(generated every pipeline run; also rendered on the dashboard Bet surface).
It contains, per run: ranking tables (trades + event types, ROI/Brier),
*every* opportunity with per-gate reasoning (accepted and rejected), entry/exit
reasoning, market conditions at entry, profitability, correlations
(measured ρ for parlays; time↔price correlations), lessons, and the
auto-generated performance questions.

**Exit reasoning** is recorded symmetrically to entry: a position's exit note
states which gate(s) flipped, the price/time at exit decision, and the
settlement source. In demo/paper mode exits are settlement at resolution
(Kalshi game markets generally close at start — check series terms) unless a
specific series supports in-play exit; never assume an exit fill price.

**Development loop (self-improving, not a static dashboard):**
1. Run pipeline → ranked report + gate-lift (`self_improve.evaluate`).
2. Read docs/06 proposals; each needs n≥20/bucket to remove an idea/gate.
3. Promote a winning idea by: preregister (new version) → backtest on history →
   OOS/paper run → demo 1-unit run → compare vs market prior (log-loss) → log.
4. Remove losers the same way, with the evidence row kept forever in docs/06.
5. Weather special study: docs/04 (forecast revisions vs price, final-forecast error).

**Correlation & ROI notes:** parlay legs use measured ρ (docs/10); portfolio
ROI rankings in the report count only *staked* accepted trades (rejected
counterfactuals have stake 0 and are excluded from ROI but included in gate
learning). Brier uses the traded side's model probability.

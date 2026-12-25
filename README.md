# SaveHumanity — self-improving gated research & trading system

A research-first system that turns full-game Monte Carlo simulations into
**gated, logged, demo-only** Kalshi trades — and learns from every accept
*and* every rejection. The main output is not predictions; it is the
**Trade Analysis & Strategy Research report** with reasoning for every
decision, ROI by event type, correlations, lessons, and open questions.

> **Kalshi DEMO only.** Real-money trading is hard-disabled in code
> (`ALLOW_REAL_MONEY = False`, non-demo hosts refused). Never put real keys here.

## Start here (new human or agent)
1. [`SUPREME_MASTER_RESEARCH_LINKS.md`](SUPREME_MASTER_RESEARCH_LINKS.md) — every link, claim board, runbook.
2. [`reports/TRADE_ANALYSIS_STRATEGY_RESEARCH.md`](reports/TRADE_ANALYSIS_STRATEGY_RESEARCH.md) — main report.
3. [`reports/SCIENTIFIC_METHOD.md`](reports/SCIENTIFIC_METHOD.md) — hypothesis → falsification criteria.
4. [`AGENT_COORDINATION.md`](AGENT_COORDINATION.md) — parallel-agent rules (Issues board).

## Quickstart (offline, no keys, no network)
```bash
pip install -r requirements.txt
python -m pytest tests/ -q                      # 49 tests
python -m savehumanity.pipeline --mode seed     # synthetic slate -> sims -> gates -> reports + dashboard
python -m http.server 8000 --directory docs     # dashboard (or push and use GitHub Pages)
```
Seed mode uses **fictional** players/teams and is labeled SYNTHETIC everywhere;
its PROVENANCE gate fails by design, so it produces projections and logged
rejections — never bets. That is the anti-hallucination guard working.

## Live DEMO (GitHub Actions, secrets required)
Set repo secrets `KALSHI_KEY_ID` + `KALSHI_PRIVATE_KEY` (Ed25519 demo key;
RSA-PSS/ECDSA PEMs also auto-detected), then:
- **Kalshi DEMO auth check** workflow — read-only `GET /portfolio/balance` first.
- **Daily slate refresh** (12:00 UTC) — official NBA stats (traditional/opponent/advanced),
  Kalshi demo markets, simulations, 10-gate evaluation, gated demo orders, reports+dashboard committed back.
- **Market price collector** (every 15 min) — price ticks (price USD × seconds-to-close),
  flags moves ≥ $0.10 with news links.
- **Settle and report** (13:30 UTC) — settles ONLY verified official finals; verifies sealed ledger.

Local live run (needs network egress to kalshi.com):
```bash
python -m savehumanity.pipeline --mode auth-check   # read-only, never trades
python -m savehumanity.pipeline --mode live         # gated demo orders only
python -m savehumanity.pipeline --mode collect      # ticks + move alerts only
```

## How decisions are made
- **Two independent estimators**: A = points-differential with home-court
  *pinned* to the measured home-win rate; B = player-rotation Monte Carlo
  (injuries redistribute minutes at 85% replacement efficiency; rest/B2B/
  3-in-4 + travel fatigue). **Their disagreement is the headline confidence
  signal**; the market-anchored blend (inverse OOS log-loss weights) prints underneath.
- **10 validation gates per signal** (freshness, provenance, EV, agreement,
  luck band, sample/MC error, injury risk, liquidity, concentration, risk limits).
  Bet requires **≥75% passed incl. hard gates** (PROVENANCE + RISK_LIMITS).
- **1-unit confidence staking**: 1 unit = 1% bankroll; units rise with edge,
  fall with disagreement (max 5). Idempotent orders — duplicates impossible by construction.
- **Tamper-evident ledger**: every pick hash-chained and published before tip;
  strategies pre-registered (frozen thresholds) before their first bet.
- **Parlays** priced at the *joint* simulated probability (shared pace factor =
  measured rho) with the naive product printed beside it. Daily legs: players
  clearing their line in 9 of last 10.
- **Weather**: NWS forecast revisions → price event study (Δprice per revision unit),
  threshold probs from the forecast distribution, actuals vs forecasts.

Universes: NBA, NFL, NCAA football, NCAA M/W basketball (games + player props);
Kalshi weather, culture, crypto, elections/politics, tech/science, mentions,
economics, commodities, finance, companies, perps/invest via the price collector + rankings.

## Layout
`savehumanity/` code · `tests/` · `data/` (seed slate, arena coords, pre-registrations, DB) ·
`reports/` (generated analysis + content-addressed snapshots) · `docs/` (Pages dashboard:
projections vs bets strictly separated) · `.github/workflows/` · `file_registry.json`
(repo-wide SHA-256 registry; generated artifacts use Windows-safe
`<slug>__sh-<hash>.<ext>` names — see `savehumanity/ids.py`).

## Honest limitations
Sandbox egress here cannot reach Kalshi/official sports hosts, and repo secrets
can't be listed with this token — live behavior is proven by mock-transport tests
and must be confirmed by the Actions auth-check run. Calibration constants are
flagged VERIFY in `reports/LIMITATIONS.md`. Nothing is claimed verified without a check.

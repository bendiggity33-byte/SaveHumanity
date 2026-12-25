# SaveHumanity — self-improving research & demo-trading system

Kalshi **demo-only** research system: full-game simulations across NBA, NFL,
NCAA football, NCAA men's & women's basketball and all Kalshi category families
(weather, culture, crypto, elections, politics, tech/science, mentions,
economics, commodities, finance, companies, perps, invest), gated by ten
validation checks per event, settled from official finals, and published as a
projection-vs-bet dashboard.

👉 **Start at [SUPREME_MASTER_RESEARCH_LINKS.md](SUPREME_MASTER_RESEARCH_LINKS.md)** — every file, workflow, report and dashboard, linked.

## Quick start (no secrets, no dependencies — Python ≥3.11 stdlib only)
```bash
python3 -m savehumanity.cli run-demo        # offline seed pipeline: simulate→gates→ledger→paper→settle
python3 -m savehumanity.cli report          # TRADE ANALYSIS report + dashboard rebuild
python3 -m savehumanity.cli parlays         # daily 9-of-10 parlay candidates with rho vs naive pricing
python3 -m savehumanity.cli verify-ledger   # tamper-evident chain check
python3 -m savehumanity.cli serve --port 8000   # dashboard preview (docs/)
python3 tests/test_system.py                # 12 unit tests (incl. RFC 8032 Ed25519 vector)
```

## Live mode (GitHub Actions)
1. Add demo credentials as repo secrets: `KALSHI_KEY_ID`, `KALSHI_PRIVATE_KEY`
   (Kalshi demo key pair — Ed25519 or RSA PEM, auto-detected).
2. Run workflow **kalshi-auth-check** (read-only: status + balance).
3. **daily-slate** then refreshes official schedules/finals, collects Kalshi
   price-time ticks, evaluates the slate through the gates, executes gated
   demo orders, settles from verified finals, and commits the rebuilt
   report/dashboard back. **live-tracking** polls prices every 5 minutes
   (or holds the WebSocket on dispatch). **pages** deploys `docs/` once
   GitHub Pages is enabled.

## Safety guarantees in code
- Production Kalshi hosts are hard-rejected (`config.assert_demo_url`); only
  `demo-api.kalshi.co` / `external-api.demo.kalshi.co` are reachable.
- Orders carry a stable idempotency key; the SQLite ledger makes duplicate
  submission impossible across retries.
- Trades place only at **≥75% gates passed (8/10)** with **1-unit confidence
  sizing** (1u = 1% bankroll, ½-Kelly, disagreement-penalized, ≤3u).
- Every pick is hashed into a tamper-evident ledger before tip; settlement
  comes only from verified official finals. Paper trades are never relabeled
  as placed.

## Key docs
- `SCIENTIFIC_METHOD.md` — hypothesis, protocol, falsification criteria
- `LIMITATIONS_AND_FLAGGED_REVIEW.md` — connector limits + flagged-for-review + decisions needed
- `SUGGESTIONS_AND_CHANGES.md` — tested ideas, verdicts, change log
- `RESEARCH_LOG.md` — GitHub research actually performed, with takeaways
- `PROJECT_BOARD.md` — parallel-agent claims & task board (Issues-backed)

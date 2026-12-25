# SaveHumanity

Autonomous research, simulation & **Kalshi DEMO-only** trading system:
two independent estimators (disagreement = headline confidence), Monte Carlo
game/prop simulation, **10 validation gates per event (≥75% to trade)**,
1-unit confidence staking, tamper-evident hash ledger with frozen strategy
pre-registrations, price-as-a-function-of-time tracking with ≥$0.10 jump
flags, weather forecast-revision analysis, and a split PROJECTION/BET
dashboard. Stdlib-only Python; GitHub Actions runs the live refresh,
read-only auth check, gated demo execution, settlement and Pages publish.

**Master index (every file, with working GitHub links):**
[SUPREME-MASTER-RESEARCH-LINKS__sh-10cee315f8e1669c.md](SUPREME-MASTER-RESEARCH-LINKS__sh-10cee315f8e1669c.md)

Quick start:
```bash
python -m unittest discover -s tests          # 18 tests
python -m sh8c4f2a9e1b7d6c.cli auth-check      # read-only Kalshi demo check (needs secrets)
python -m sh8c4f2a9e1b7d6c.cli run-cycle       # ingest → simulate → gate → ledger → report/dashboard
python -m sh8c4f2a9e1b7d6c.cli settle          # settle ledger from official finals
```
Demo only, ever. Sample data is labelled SAMPLE everywhere and can only
paper-trade; live demo orders require passing auth + official provenance.

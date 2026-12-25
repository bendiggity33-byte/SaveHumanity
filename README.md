# SaveHumanity — self-improving research & demo-trading system

Full-game simulation → 10 validation gates (≥75% + hard gates) → standardized
**1-unit** demo trades on **Kalshi demo only** → tamper-evident ledger →
settlement from verified official finals → ranked trade analysis → evidence-based
self-improvement. Sports: NBA, NFL, NCAA football, NCAA M/W basketball.
Kalshi categories: weather, culture, crypto, elections/politics, tech/science,
mentions, economics, commodities, finance, companies, perps/invest (live discovery).

## Start here
- 📑 **Master links:** [SUPREME_MASTER_RESEARCH_LINKS.md](SUPREME_MASTER_RESEARCH_LINKS.md)
- 📊 **Trade analysis (main report):** [reports/TRADE_ANALYSIS_STRATEGY_RESEARCH.md](reports/TRADE_ANALYSIS_STRATEGY_RESEARCH.md)
- 🖥️ **Dashboard:** `dashboard/index.html` (GitHub Pages workflow deploys `dashboard/`)
- 🚩 **Flagged for review:** [docs/13_flagged_for_review.md](docs/13_flagged_for_review.md)

## Run it
```bash
pip install cryptography            # optional locally; openssl Ed25519 fallback works
PYTHONPATH=src python -m savehumanity.pipeline --mode sample   # offline verified sample (labelled SYNTHETIC)
PYTHONPATH=src python -m unittest discover -s tests -v         # 17 tests
python tools/freeze_prereg.py                                  # publish prereg hashes
```
Live demo (in GitHub Actions, where the secrets live):
set repo secrets `KALSHI_KEY_ID` + `KALSHI_PRIVATE_KEY` (demo keys from demo.kalshi.co),
run workflow **“Kalshi demo auth check (read-only)”** first, then enable
`ENABLE_LIVE_DEMO=1` only for intentional demo sends. Production hosts are refused in code.

## Key rules
Projection (safe) and Bet (gated) surfaces are never mixed · headline confidence =
estimator **disagreement** (blend underneath) · home-court pinned to measured
home-win rate · luck |z|≥2 blocks leaning on a team · parlays priced with measured
ρ next to the naive product · no settlement without a verified official final ·
every accepted *and rejected* opportunity is logged with reasoning.

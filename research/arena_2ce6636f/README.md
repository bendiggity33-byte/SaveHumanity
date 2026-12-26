# Isolated live evidence / arena-2ce6636f

Branch: `arena/2ce6636f-savehumanity` · coordination: [claim #104](https://github.com/bendiggity33-byte/SaveHumanity/issues/104), [board #25](https://github.com/bendiggity33-byte/SaveHumanity/issues/25).

**Kalshi DEMO only.** This scope never writes the canonical SQLite, root registry/master, shared reports or shared dashboard. It reads the checked-in canonical DB in SQLite `mode=ro` for historical context. Browser captures are selective transcriptions, not full API data or executable provenance. An order acknowledgment is not a verified fill.

## Reproduce offline

From the repository root:

```bash
python -m venv .venv
.venv/bin/python -m pip install -r research/arena_2ce6636f/requirements__sh78436f11dedde565.txt
.venv/bin/python -m pytest research/arena_2ce6636f/test_research__sh78436f11dedde565.py -q
.venv/bin/python -m research.arena_2ce6636f.engine__sh78436f11dedde565 --mode snapshot --date 2026-12-26
.venv/bin/python -m research.arena_2ce6636f.render__sh78436f11dedde565 --snapshot research/arena_2ce6636f/snapshot__sh78436f11dedde565.json
```

Open [`docs/arena_2ce6636f/index.html`](../../docs/arena_2ce6636f/index.html) directly, or run `python -m http.server 8000 --directory docs` and open `http://localhost:8000/arena_2ce6636f/`. The GitHub Pages path after integration is `https://bendiggity33-byte.github.io/SaveHumanity/arena_2ce6636f/`.

- [Compact dashboard data](../../docs/arena_2ce6636f/daily_slate__sh78436f11dedde565.json)
- [Trade analysis report](../../docs/arena_2ce6636f/trade_analysis__sh78436f11dedde565.md)
- [Frozen preregistration](preregistration__sh78436f11dedde565.json)
- [Selective browser evidence](browser_evidence__sh78436f11dedde565.json)

## CLI modes

- `snapshot`: offline canonical read-only export plus selective browser evidence. No network, no order.
- `auth-check`: `GET /portfolio/balance` only; requires `KALSHI_KEY_ID` and `KALSHI_PRIVATE_KEY`. Missing keys are reported explicitly; no order.
- `collect`: public Kalshi demo REST plus official NBA/NFL/NCAA/NWS feeds; no orders. It stores raw responses and SHA-256s in the ignored isolated directory.
- `live`: explicit opt-in; authenticates, reconciles remote orders/fills, collects official history, evaluates gates, and may place gated DEMO orders. It never retries an uncertain POST automatically. Exit and settlement paths require independently verified fills/finals respectively.

Examples (network and GitHub Actions secrets are separate from this sandbox):

```bash
python -m research.arena_2ce6636f.engine__sh78436f11dedde565 --mode auth-check
python -m research.arena_2ce6636f.engine__sh78436f11dedde565 --mode collect --max-pages 2
python -m research.arena_2ce6636f.engine__sh78436f11dedde565 --mode live --history-games 35 --max-orders 10
```

`--output` can target an ignored artifact file; `--state` can isolate SQLite further. The scheduled workflow collects public evidence every 15 minutes; `live` is only run when explicitly dispatched. Workflow artifacts include the isolated publication, snapshot, SQLite and raw official payloads, never credentials.

## Model and limitations

- `SH-2CE6636F-FULLGAME-DUAL-v1`: NBA full-game only, 10 gates, trade ≥75% (8/10) including hard PROVENANCE and RISK. 1 unit = 1% bankroll; max 1 unit per trade and 20 units/day; event exposure ≤20%.
- A = official traditional/opponent points; B = official advanced pace/offense/defense Monte Carlo. Disagreement is the headline. Equal blend until 100 independently verified out-of-sample pairs support calibration. HCA is unavailable below 30 verified official finals.
- `SH-2CE6636F-PROP-9OF10-v1`: an observational inclusive 9-of-10 screen, not a calibrated probability or executable player-prop strategy. Joint parlay probability remains unavailable without measured ρ.
- 7% fee and NBA margin SD=12 are preregistered assumptions, not claims of an exact measured Kalshi fee or calibrated volatility. Quotes are USD; seconds-to-close are measured at capture. Zero-size boundary quotes are not tradable liquidity.
- The sandbox shell could not reach public non-GitHub hosts due TLS EOF; browser fetch independently verified selected official/demo pages. GitHub Actions uses its own network and secrets. Private account authentication and fills were not independently reverified in this sandbox.
- Canonical historical orders are not this session’s fills. The root registry baseline test was already failing before this scope; it is shared and intentionally not modified.

# SUPREME MASTER RESEARCH LINKS — session sh670aea0a supplement

Scoped supplement (session `arena/670aea0a-savehumanity`, claim
https://github.com/bendiggity33-byte/SaveHumanity/issues/259) to the shared
`SUPREME_MASTER_RESEARCH_LINKS.md`. It is deliberately scoped so parallel
agents (#255/#256/#257) never write the same file. Integration agent: merge
§1 into the shared master document after the branch merges; §1 links are on
branch `arena/670aea0a-savehumanity` until then.

Repo: https://github.com/bendiggity33-byte/SaveHumanity

## 1. This session's resources (branch links — live after push, main after merge)

| Resource | Link | What it is |
|---|---|---|
| Session analysis engine | [sh670aea0a__session_analysis.py](https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/670aea0a-savehumanity/sh_670aea0a/sh670aea0a__session_analysis.py) | Read-only engine reusing canonical gates/staking/exits/ledger/rho; regenerates everything below. |
| Machine-readable payload | [sh670aea0a__payload.json](https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/670aea0a-savehumanity/sh_670aea0a/sh670aea0a__payload.json) | All figures: ablation, trades+gates, rankings, staking rows (193), exit replay, time×price, weather, slate, calibration, correlations, Q1–Q16. |
| TRADE ANALYSIS & STRATEGY RESEARCH | [sh670aea0a__TRADE_ANALYSIS_AND_STRATEGY_RESEARCH.md](https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/670aea0a-savehumanity/sh_670aea0a/sh670aea0a__TRADE_ANALYSIS_AND_STRATEGY_RESEARCH.md) | Main report: every trade's entry/exit reasoning, ranked tables, gate ablation, 1-unit standardization, exit counterfactual, weather/time-price summaries, ranked questions. |
| Daily slate price×time | [sh670aea0a__DAILY_SLATE_PRICE_TIME.md](https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/670aea0a-savehumanity/sh_670aea0a/sh670aea0a__DAILY_SLATE_PRICE_TIME.md) | Full-game moneyline slate (USD bid/ask/mid + seconds to close), prop markets, nine-of-ten legs, daily parlay naive vs rho. |
| Dashboard (source) | [sh670aea0a__dashboard.html](https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/670aea0a-savehumanity/sh_670aea0a/sh670aea0a__dashboard.html) | Presentable dashboard; projection vs bet surfaces separated, disagreement headline. |
| Dashboard (Pages copy) | [docs/sh670aea0a__dashboard.html](https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/670aea0a-savehumanity/docs/sh670aea0a__dashboard.html) | Same file under `docs/` so `pages.yml` publishes it on merge to main. |
| Pre-registration amendment | [sh670aea0a__preregistration_amendment.md](https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/670aea0a-savehumanity/sh_670aea0a/sh670aea0a__preregistration_amendment.md) | Frozen SH-STRAT-007 spec (hash inside) for the integration agent to freeze in-DB before first bet. |
| Tests | [test_sh670aea0a__session_analysis.py](https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/670aea0a-savehumanity/tests/test_sh670aea0a__session_analysis.py) | 8 tests incl. read-only DB-hash invariance. |
| Session log | [SESSION_LOG__sh670aea0a.md](https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/670aea0a-savehumanity/SESSION_LOG__sh670aea0a.md) | Verification performed, results, explicit non-goals. |
| Limitations (scoped) | [LIMITATIONS_AND_FLAGGED_REVIEW__sh670aea0a.md](https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/670aea0a-savehumanity/LIMITATIONS_AND_FLAGGED_REVIEW__sh670aea0a.md) | L1–L8 + flagged items for manual review; merge into shared log. |
| This document | [SUPREME_MASTER_RESEARCH_LINKS__sh670aea0a.md](https://github.com/bendiggity33-byte/SaveHumanity/blob/arena/670aea0a-savehumanity/SUPREME_MASTER_RESEARCH_LINKS__sh670aea0a.md) | Scoped master-links supplement. |

## 2. Canonical system of record (main — verified via GitHub API 2026-12-28)

| Resource | Link |
|---|---|
| Canonical DB (signals/gates/trades/ticks/ledger) | [data/savehumanity.db](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/data/savehumanity.db) |
| Pipeline (auth-check → collect/live → settle → exits → reports) | [savehumanity/pipeline.py](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/savehumanity/pipeline.py) |
| 10-gate validation (≥75% = 8/10 + hard gates) | [savehumanity/validation.py](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/savehumanity/validation.py) · [gates config](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/config/hafa91b6a7d6__gates.json) |
| 1-unit confidence staking v2 | [savehumanity/staking.py](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/savehumanity/staking.py) · [staking config](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/config/ha7ce56db0e4__staking.json) |
| Exit discipline v3 (penny guard) | [savehumanity/exits.py](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/savehumanity/exits.py) |
| Dual estimators (pinned HCA, luck z, injury flow) | [savehumanity/estimators.py](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/savehumanity/estimators.py) · [simulation.py](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/savehumanity/simulation.py) |
| Tamper-evident ledger + pre-registrations | [savehumanity/ledger.py](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/savehumanity/ledger.py) |
| Consolidated scheduled workflow (owns cron) | [canonical cycle sh76c8e7e5](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/.github/workflows/4304657a8666b4e7__savehumanity_canonical_cycle__sh76c8e7e5.yml) |
| CI (tests + seed smoke) | [ci.yml](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/.github/workflows/ci.yml) |
| GitHub Pages deploy (docs/) | [pages.yml](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/.github/workflows/pages.yml) |
| Published dashboard shell | [docs/index.html](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/docs/index.html) · [dashboard/index.html](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/dashboard/index.html) |
| Shared master links (full fleet index) | [SUPREME_MASTER_RESEARCH_LINKS.md](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/SUPREME_MASTER_RESEARCH_LINKS.md) |
| Shared limitations log | [LIMITATIONS_AND_FLAGGED_REVIEW.md](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/LIMITATIONS_AND_FLAGGED_REVIEW.md) |
| Coordination board (JSON) | [data/h04781b50083__coordination_board.json](https://github.com/bendiggity33-byte/SaveHumanity/blob/main/data/h04781b50083__coordination_board.json) |

## 3. External official references (verified this session)

- Kalshi API keys/signing (Ed25519 or RSA-PSS, timestamp+method+path):
  https://docs.kalshi.com/getting_started/api_keys
- Kalshi authenticated quick start (demo base URL):
  https://docs.kalshi.com/getting_started/quick_start_authenticated_requests
- Kalshi WebSocket quick start (demo WS host):
  https://docs.kalshi.com/getting_started/quick_start_websockets
- Kalshi demo REST base: `https://external-api.demo.kalshi.co/trade-api/v2`
  (also `https://demo-api.kalshi.co/trade-api/v2`); demo WS:
  `wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2`.
  Secrets (never committed): `KALSHI_KEY_ID`, `KALSHI_PRIVATE_KEY`.

## 4. Integration checklist for the merge agent

1. Freeze SH-STRAT-007 in `preregistrations` (hash in §1 amendment) before
   any bet under it.
2. Merge §1 rows into shared `SUPREME_MASTER_RESEARCH_LINKS.md`; flip branch
   URLs to `/blob/main/`.
3. Merge scoped limitations L1–L8 into shared limitations log.
4. Confirm Pages serves `/sh670aea0a__dashboard.html` from docs/.
5. Dispatch canonical workflow `auth-check` then `collect` from Actions
   egress (this sandbox cannot reach Kalshi — L1/L2).

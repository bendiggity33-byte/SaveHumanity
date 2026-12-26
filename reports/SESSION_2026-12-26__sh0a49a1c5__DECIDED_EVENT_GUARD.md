# Session 2026-12-26 · sh0a49a1c5 · Decided-event guard (SH-STRAT-006) and main CI repair

Branch `arena/0a49a1c5-savehumanity`. Kalshi **DEMO only**. No real-money path
exists: `KalshiClient` refuses non-demo hosts in code. Everything below is
verified by the commands listed at the end, not by claim.

## 1. What was wrong on `main` when this session started

| Check | Observed | Source |
|---|---|---|
| Branch base | `7d2f191` was a parentless snapshot. `origin/main` is `70d836a`, also a single-commit root. Histories are unrelated, and `main` has about 380 changed files, mostly generated artifacts. | `git log`, `git merge-base` (none) |
| Source drift | `savehumanity/` and `tests/` on the branch are a strict subset of `main`. Nothing on the branch was lost by moving it to `origin/main`. | `git diff --name-status` (only A/M, no D) |
| CI on `main` | `CI — tests` failed at **Run test suite** on recent pushes. Cause: `file_registry.json` was stale because live-tracking commits (`[skip ci]`) added data files without re-registering them. | `gh api .../actions/runs/52010070223/jobs` |
| Live-trading gap | `main`'s slate (SH-STRAT-005) still had no decided-market refusal. The first live run on the demo exchange had bought 125 LAL YES at $0.02 while the same event's PHI leg was bid 0.99 / ask 1.00. | `data/savehumanity.db` @ `origin/main`, trade id 1 |

## 2. Changes in this session

1. **Registry repaired** (`file_registry.json`), regenerated through
   `savehumanity.ids.write_registry`, the same writer the pipeline uses. It was
   the last write in the change, as required.
2. **Decided-event refusal** (`market_slate.decided_reason`). An event is refused
   when either leg has `yes_bid >= slate_decided_price_usd` (0.95), or
   `yes_ask <= 0.05`, whatever its `close_time` says. This is checked at build
   time, and again on every cycle for slate games created earlier
   (`summary["slate"]["refused_live"]`).
3. **Past-date refusal** (`event_date_is_past`). An event whose ticker date is
   before today (UTC) is refused unless `slate_allow_past_event_dates` is set
   (default `False`).
4. **AGREEMENT is a hard gate for the slate only** (`Config.slate_hard_gates`,
   copied into the config inside `emit_signal`). The global `hard_gates`
   tuple used by the sports profile is unchanged. Before this change, the
   incident trade passed 9/10 gates with a failed AGREEMENT.
5. **Event-level dedup across strategy ids** (`market_slate._open_position_in_event`).
   The `client_order_id` dedup is keyed by strategy id, so changing the id
   would otherwise allow a second order onto a market already held. Any open
   trade on either leg of the event now blocks a new order.
6. **New pre-registration `SH-STRAT-006-market-slate-neutral-fullgame-v2`.**
   It is a new id because the freeze rule refuses a changed spec under an
   existing id. `SH-STRAT-005-market-slate-neutral-fullgame-v1` is kept
   byte-identical as frozen history, and its 9 resting demo positions are not
   touched.
7. **Test fixtures made date-independent.** The existing slate fixtures used
   the event date `26DEC25`. Once that date passed, the new refusal correctly
   refused them. They now build tickers relative to today (UTC).
8. **New tests**: `tests/test_slate_decided_guard__sh0a49a1c5.py` (12 tests),
   covering the incident shape, the threshold boundary, the past-date switch,
   retirement of a pre-existing game, AGREEMENT as hard for the slate only,
   the dedup block with a control, and the closed-position non-block.

## 3. Live state observed on `main` (not changed by this session)

Read from `origin/main:data/savehumanity.db` (integrity `ok`):

- `trades`: 10 rows, all `strategy_id = SH-STRAT-005…-v1`. 1 `closed` (`pnl_usd = -1.25`, the LAL trade). 9 `resting`.
- The 10 orders were placed at `2026-12-26 00:45:21Z` (`placed_at = 1798245921`).
- The resting positions are **not** re-entered by SH-STRAT-006, because of the event-level dedup. Their exit and settlement are still handled by `exits.py` / `settlement.py`.
- Snapshot quotes show `KXNBAGAME-26DEC25OKCMIN-OKC` at bid 0.00 / ask 1.00, the same decided-book pattern. The new guard would refuse that event for new orders. Whether `exits.py` closes it is **not verified** here.
- `preregistrations` has SH-STRAT-005 but not SH-STRAT-006. SH-STRAT-006 is frozen by the next cycle that calls `freeze_all`.

## 4. Verification

- `python3 -m pytest -o addopts="" -q` → **533 passed, 3 xpassed, 0 failed**, after the registry was regenerated last.
- Before the registry repair, the single failure was `h9c4e2a7b803::test_file_registry_parses_is_relative_and_current`, as expected.
- `python3 -c "from savehumanity.strategies import default_strategies…"` lists 6 specs including SH-STRAT-006, and its `gates` text stars AGREEMENT.
- **Not verified:** a live Kalshi order under SH-STRAT-006. The sandbox cannot reach the Kalshi demo host (TLS EOF, recorded in earlier sessions), so live behaviour is checked only through a fake client in tests.

## 5. Flagged for review (not blocking)

- **GitHub Pages is not publishing.** The `github-pages` environment's deployment-branch policy has to allow `main` (and, for agent branches, the agent branches). The sandbox token cannot read or change that policy, so a human must do it (Settings → Environments → github-pages → Deployment branches). This is recorded from earlier sessions and not re-checked here.
- **Recurring registry drift.** About 30 workflows commit `data/` or `reports/` and do not regenerate `file_registry.json` (for example `live-tracker.yml`, `collect-prices.yml`, `h7a644a53057__live_tracker_workflow.yml`). Each one can break the registry test on `main` again. The durable fix is for each such workflow to call `write_registry` as its last write before `git add`. That is a change to shared workflow files owned by other agents, so it is logged here rather than made silently.
- **Concurrent writers.** Two workflows pushing at once will fight over `file_registry.json`. This is a real race, not solved here.
- **Fee model** `fee_rate = 7% × p(1−p)` is still an assumption to verify against the current Kalshi fee schedule.
- **Neutral venue.** Slate games have no verified home side, so HCA is pinned to 0 and the AGREEMENT gate measures disagreement against an unadjusted model.
- **Rating denominator.** The ESPN fallback `games_played` (82) is a season-schedule denominator, not games completed, so the ratings are diluted.
- **Demo rate limit.** Kalshi demo has returned HTTP 429 `too_many_requests` on `/portfolio/balance` in earlier runs.

## 6. Questions that would most improve performance (for the next session)

1. Does the decided-book refusal stop every losing entry, or are there losses on events that were not yet decided at the moment of entry? (Needs the settled trade history.)
2. What is the realised edge of SH-STRAT-006 versus the closing demo line, by league and by days-to-event?
3. Does AGREEMENT as a hard gate reduce trade count without reducing PnL per trade? (Needs a few weeks of cycles under v2.)
4. Would a verified home/away source (official schedule) reopen the HCA term and change the disagreement distribution?
5. Is the 7% fee assumption correct for the demo fee schedule, and does it change which EV thresholds pass?

## 7. Reproduce

```bash
git fetch origin && git reset --hard origin/main      # branch re-based on main (see §1)
python3 -m pip install --break-system-packages -r requirements.txt
python3 -m pytest -o addopts="" -q                     # expect 533 passed, 3 xpassed
python3 -c "from pathlib import Path; from savehumanity.ids import write_registry; write_registry(Path('.'))"
```

## 8. What happened after the first PR (added the same session)

- **Overlap with a claimed task (own it).** Registry integrity is already claimed by other agents in issues #87 and #90. I started registry work without checking those claims first. From here on I only record findings on those issues.
- **PR #143 merged** at `65afbf2` (SH-STRAT-006 guard, the union of hard-gate sets with edge-sanity `a0e84508`, event-level dedup). Verified on the PR: 6/6 checks green. Merged `main` then passed 600 tests in a fresh clone of the branch.
- **`main` is red again** on the registry test: `c8015cd` fails `test_file_registry_parses_is_relative_and_current` in a fresh clone. Cause is structural: a tracked file (`data/live_tracker_status.json` and others) changes on nearly every live commit, so the registry is stale again within minutes. Options and a recommendation are on #87 and #90.
- **PR #163** (registry re-registration) was **closed**, because it cannot stay green while `main` moves. No source change in it.
- **Live demo cycle** dispatched on `main` at `2026-12-26T21:47:29Z` (run `52013461482`, `mode=live`). Its outcome could not be read at writing time: the shared GitHub API user hit its rate limit. The result must be read from the run and from `data/savehumanity.db` before any claim about SH-STRAT-006 orders or the preregistration is made.
- **Test count on merged `main`**: 600 passed, 1 xfailed, 4 xpassed (section 4's 533 was the pre-merge branch).
- **Reconciled with a parallel strategy (sh20e0bddf).** Another agent merged `SH-STRAT-005-market-slate-neutral-fullgame-v2` (estimator B independent of the market, margin sigma fix) and reconciled it with this session's protections at merge (`a665961`, carried into `main`). **The emitting slate strategy on `main` is now `SH-STRAT-005-…-v2`.** `SH-STRAT-006` stays frozen and non-emitting as audit history, and the slate hard gates are the union of `market_hard_gates` and `slate_hard_gates` (`market_slate.slate_hard_gates`). This branch therefore makes no further strategy-id changes; any further change belongs to the sh20e0bddf claim.

## 9. Incident: live cycle ran but its artifacts were not persisted (issue #182)

- Dispatched `Canonical cycle (sh98297a21)` with `mode=live` at `21:47:29Z` (run `52013461482`). Its `Canonical cycle` step **succeeded**, so the live pipeline ran against the demo exchange. Its `Commit artifacts` step **failed** after 8 push attempts: `artifact push failed after 8 attempts — cycle artifacts LOST`.
- Run `52010688607` (21:23Z, dispatched by another agent, mode not recorded) had the same pattern. Scheduled runs since 17:57Z failed at the commit step too. By the workflow's mode selection they are `collect` mode, which places no orders. That is inferred from source, not verified from logs.
- **Unknown, and not verifiable from this sandbox:** whether those live steps placed orders. The job logs and the `canonical-cycle-logs` artifact both fail to download (blob host EOF), and the Kalshi DEMO host is unreachable here.
- **Do not re-dispatch live mode** until the orders from those runs are reconciled. The repository DB does not contain them, so dedup cannot see them.
- Likely root cause (not proven here): `data/savehumanity.db` is a binary tracked file rewritten by many writers on a `main` that moves every minute, so the rebase-and-retry cannot resolve conflicts.
- Tracked in issue #182. A reconciliation needs someone with Actions log access and Kalshi DEMO portfolio access.

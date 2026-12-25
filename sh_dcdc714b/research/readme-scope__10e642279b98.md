# sh_dcdc714b — persistent WebSocket tracker pack (Kalshi demo)

**Session:** arena-dcdc714b-savehumanity · **Claim:** [issue #83](https://github.com/bendiggity33-byte/SaveHumanity/issues/83)
· **Task:** [#39](https://github.com/bendiggity33-byte/SaveHumanity/issues/39) (persistent WS tracker host vs cron polling)
· **Branch:** `arena/dcdc714b-savehumanity`

Non-overlapping scope: `sh_dcdc714b/`, workflow
`sh-dcdc714b-ws-tracker__1f618829c736.yml`, root doc
`SUPREME_MASTER_RESEARCH_LINKS_dcdc714b.md`. The integration agent's files
(`savehumanity/tracking.py`, `live-tracker.yml`) are untouched — wiring is
requested on the board.

## The design (why this answers #39)

GitHub hosted jobs cap at 6 hours, so true 24/7 streaming needs either an
external host or a self-restarting design. This pack implements the
self-restarting one, measured against the repo's previous approach:

| Design | Window / period | Duty cycle |
|---|---|---|
| before: bounded cron window (`ws-tracker__sh-…`) | 50 min / 2 h | **41.7%** |
| **this pack: 350-min segments on a 6-h staggered cron** | 350 min / 6 h | **97.2%** |
| external host (runbook option) | — | ~100% |

Inside a segment the daemon reconnects with exponential backoff (1s→60s)
on any disconnect, treats 30 s of silence as a dead socket (heartbeat
timeout), and appends deduplicated ticks to day-rotated JSONL — so segment
handoffs and reconnects never duplicate rows. Full trade-off analysis:
`data/persistence-runbook__7bedef8ecbb7.md`.

## Guarantees (each covered by tests)

- reconnect + capped backoff after server-initiated disconnects;
- heartbeat timeout on silent sockets;
- dedup on (ticker, second, price), resumed across process restarts;
- day rotation + 7-day retention; first 50 raw frames/day captured for
  live-schema evidence (FLAG-WS-AUTH);
- early stop with a recorded limitation after 8 consecutive connect
  failures (missing secrets / unreachable endpoint) — never fabricates;
- refuses to run with zero configured tickers.

## Quick start

```bash
pip install -r sh_dcdc714b/requirements__56dc826ca827.txt
python -m pytest sh_dcdc714b/tests -q              # 25 tests
python -m sh_dcdc714b self-test                    # E2E vs in-process mock
python -m sh_dcdc714b self-test --flaky-after 10   # reconnect path
python -m sh_dcdc714b run --budget-minutes 350 \
    --state-dir sh_dcdc714b/data/ws-state \
    --tickers-file 'sh_dcdc714b/data/track-list__*.txt'
python -m sh_dcdc714b stats --state-dir sh_dcdc714b/data/ws-state
python -m sh_dcdc714b runbook                      # write the runbook
python -m sh_dcdc714b verify
```

Live auth: `KALSHI_KEY_ID` + `KALSHI_PRIVATE_KEY` env (Ed25519) produce
the signed WS handshake headers (scheme verified against Kalshi's official
starter code in session arena-c3c1f71f); without them the daemon attempts
an unauthenticated handshake and records any rejection.

## Track list

`data/track-list__70203ae5fe05.txt` — one ticker per line; populate from
live market discovery (demo REST `/markets`). Tickers can also come from
`--tickers` or the `KALSHI_TRACK_TICKERS` env var.

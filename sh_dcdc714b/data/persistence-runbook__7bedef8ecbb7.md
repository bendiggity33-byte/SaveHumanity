# Persistent WebSocket tracker — host evaluation & runbook

Session arena-dcdc714b-savehumanity · answers coordination issue #39 (persistent WS tracker host vs cron polling).

## Measured coverage

| Design | Window | Period | Duty cycle |
|---|---|---|---|
| status quo (bounded cron window) | 50 min | 120 min | **41.7%** |
| this pack (self-restarting segments) | 350 min | 360 min | **97.2%** |
| external host | — | — | ~100% |

GitHub hosted-runner jobs are capped at 6 hours, so a scheduled 6-hour cadence with 5h50m wall-clock budget (leaving margin for checkout/install/commit) is the maximum lawful coverage inside Actions. The handoff gap (~5-10 min: queue time + setup) is the only blind window.

## Options considered

| Option | Example | Duty | Pros | Cons | Verdict |
|---|---|---|---|---|---|
| status-quo: bounded cron poll + short WS window | ws-tracker__sh-411b692f6e42df65.yml (50 min / 2 h) | 42% | simple; no long jobs; state committed each window | ~42% coverage; blind windows of ~70 min; reconnect churn | **superseded** |
| self-restarting segment daemon (THIS pack) | sh-dcdc714b-ws-tracker (350 min segments / 6 h cron) | 97% | ~97% coverage within the Actions 6h job cap; reconnect with backoff inside segments; day-rotated deduped state; no keepalive hacks; same code on any host | ~5-10 min gap per handoff (queue + checkout + install); still not tick-continuous across the handoff | **recommended for hosted Actions** |
| keepalive ping hacks (curl API self-trigger loop) | community ' eternal' workflow patterns | 100% | continuous job | violates the spirit of Actions usage policies; brittle; still bounded by 6h job cap on hosted runners unless abusing workflow_dispatch chains — flagged as not advisable | **not recommended** |
| external persistent host (VM/container/PaaS) | small always-on worker running `python -m sh_dcdc714b run --budget-minutes 100000` | 100% | true 24/7 streaming; zero handoff gaps | needs infra + secrets outside GitHub; owner cost/ops decision; repo owner must provision (no credentials in repo) | **best if the owner provisions a host; daemon code is identical** |

## Operating the recommended design

```bash
# Actions (scheduled every 6h by the workflow):
python -m sh_dcdc714b run --budget-minutes 350 \
    --state-dir sh_dcdc714b/data/ws-state \
    --tickers-file sh_dcdc714b/data/track-list__*.txt

# Any long-lived host (identical code, bigger budget):
python -m sh_dcdc714b run --budget-minutes 100000 ...
```

Behavior guarantees (all covered by tests):

- reconnect with exponential backoff 1s→60s on disconnect;
- 30 s heartbeat timeout: a silent socket is dead, not a quiet market;
- dedup on (ticker, second, price) — segment handoffs and re-delivered
  ticks never duplicate rows;
- day-rotated JSONL, 7-day retention, first-50-raw-frames-per-day
  captured for live-schema verification (FLAG-WS-AUTH);
- stops early with a recorded limitation after 8 consecutive connect
  failures (unreachable endpoint / missing demo secrets) — never
  fabricates ticks.

## Integration path (for agent #5)

`savehumanity/tracking.py`'s REST poller and this pack write the same (epoch_s, price) row shape; wiring the daemon in as the primary source with REST poll as fallback is a small change inside the integration agent's files (requested on the board — not done here to keep scopes non-overlapping).


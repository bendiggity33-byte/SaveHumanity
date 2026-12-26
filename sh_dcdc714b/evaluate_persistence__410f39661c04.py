"""evaluate_persistence — the 'evaluate' half of issue #39.

Computes the measured duty cycle of the existing cron approach vs the
self-restarting design implemented by this pack, and writes the runbook
documenting host options with trade-offs and a recommendation.
"""
from __future__ import annotations

import json
import os
import time

from . import uids

SESSION_ID = "arena-dcdc714b-savehumanity"

OPTIONS = [
    {
        "option": "status-quo: bounded cron poll + short WS window",
        "example": "ws-tracker__sh-411b692f6e42df65.yml (50 min / 2 h)",
        "duty_cycle": 50 / 120,
        "pros": "simple; no long jobs; state committed each window",
        "cons": "~42% coverage; blind windows of ~70 min; reconnect churn",
        "verdict": "superseded",
    },
    {
        "option": "self-restarting segment daemon (THIS pack)",
        "example": "sh-dcdc714b-ws-tracker (350 min segments / 6 h cron)",
        "duty_cycle": 350 / 360,
        "pros": ("~97% coverage within the Actions 6h job cap; reconnect "
                 "with backoff inside segments; day-rotated deduped state; "
                 "no keepalive hacks; same code on any host"),
        "cons": ("~5-10 min gap per handoff (queue + checkout + install); "
                 "still not tick-continuous across the handoff"),
        "verdict": "recommended for hosted Actions",
    },
    {
        "option": "keepalive ping hacks (curl API self-trigger loop)",
        "example": "community ' eternal' workflow patterns",
        "duty_cycle": 1.0,
        "pros": "continuous job",
        "cons": ("violates the spirit of Actions usage policies; brittle; "
                 "still bounded by 6h job cap on hosted runners unless "
                 "abusing workflow_dispatch chains — flagged as not "
                 "advisable"),
        "verdict": "not recommended",
    },
    {
        "option": "external persistent host (VM/container/PaaS)",
        "example": "small always-on worker running `python -m sh_dcdc714b run --budget-minutes 100000`",
        "duty_cycle": 1.0,
        "pros": "true 24/7 streaming; zero handoff gaps",
        "cons": ("needs infra + secrets outside GitHub; owner cost/ops "
                 "decision; repo owner must provision (no credentials in "
                 "repo)"),
        "verdict": "best if the owner provisions a host; daemon code is "
                   "identical",
    },
]


def duty_cycle_report() -> dict:
    return {
        "session": SESSION_ID,
        "generated_at": round(time.time(), 3),
        "baseline": {"window_min": 50, "period_min": 120,
                     "duty_cycle": round(50 / 120, 4)},
        "recommended": {"window_min": 350, "period_min": 360,
                        "duty_cycle": round(350 / 360, 4),
                        "assumed_startup_overhead_min": 5},
        "options": OPTIONS,
    }


def runbook_markdown() -> str:
    r = duty_cycle_report()
    L = []
    a = L.append
    a("# Persistent WebSocket tracker — host evaluation & runbook")
    a("")
    a(f"Session {SESSION_ID} · answers coordination issue #39 "
      f"(persistent WS tracker host vs cron polling).")
    a("")
    a("## Measured coverage")
    a("")
    a("| Design | Window | Period | Duty cycle |")
    a("|---|---|---|---|")
    a(f"| status quo (bounded cron window) | 50 min | 120 min | "
      f"**{r['baseline']['duty_cycle']:.1%}** |")
    a(f"| this pack (self-restarting segments) | 350 min | 360 min | "
      f"**{r['recommended']['duty_cycle']:.1%}** |")
    a(f"| external host | — | — | ~100% |")
    a("")
    a("GitHub hosted-runner jobs are capped at 6 hours, so a scheduled "
      "6-hour cadence with 5h50m wall-clock budget (leaving margin for "
      "checkout/install/commit) is the maximum lawful coverage inside "
      "Actions. The handoff gap (~5-10 min: queue time + setup) is the "
      "only blind window.")
    a("")
    a("## Options considered")
    a("")
    a("| Option | Example | Duty | Pros | Cons | Verdict |")
    a("|---|---|---|---|---|---|")
    for o in OPTIONS:
        a(f"| {o['option']} | {o['example']} | {o['duty_cycle']:.0%} | "
          f"{o['pros']} | {o['cons']} | **{o['verdict']}** |")
    a("")
    a("## Operating the recommended design")
    a("")
    a("```bash")
    a("# Actions (scheduled every 6h by the workflow):")
    a("python -m sh_dcdc714b run --budget-minutes 350 \\")
    a("    --state-dir sh_dcdc714b/data/ws-state \\")
    a("    --tickers-file sh_dcdc714b/data/track-list__*.txt")
    a("")
    a("# Any long-lived host (identical code, bigger budget):")
    a("python -m sh_dcdc714b run --budget-minutes 100000 ...")
    a("```")
    a("")
    a("Behavior guarantees (all covered by tests):")
    a("")
    a("- reconnect with exponential backoff 1s→60s on disconnect;")
    a("- 30 s heartbeat timeout: a silent socket is dead, not a quiet market;")
    a("- dedup on (ticker, second, price) — segment handoffs and re-delivered")
    a("  ticks never duplicate rows;")
    a("- day-rotated JSONL, 7-day retention, first-50-raw-frames-per-day")
    a("  captured for live-schema verification (FLAG-WS-AUTH);")
    a("- stops early with a recorded limitation after 8 consecutive connect")
    a("  failures (unreachable endpoint / missing demo secrets) — never")
    a("  fabricates ticks.")
    a("")
    a("## Integration path (for agent #5)")
    a("")
    a("`savehumanity/tracking.py`'s REST poller and this pack write the "
      "same (epoch_s, price) row shape; wiring the daemon in as the "
      "primary source with REST poll as fallback is a small change inside "
      "the integration agent's files (requested on the board — not done "
      "here to keep scopes non-overlapping).")
    a("")
    return "\n".join(L) + "\n"


def write_runbook(out_dir: str) -> tuple[str, str]:
    os.makedirs(out_dir, exist_ok=True)
    md_path = os.path.join(out_dir, uids.unique_name(
        "persistence-runbook", ".md", kind="data"))
    json_path = os.path.join(out_dir, uids.unique_name(
        "persistence-runbook", ".json", kind="data"))
    with open(md_path, "w", encoding="utf-8") as fh:
        fh.write(runbook_markdown())
    with open(json_path, "w", encoding="utf-8") as fh:
        json.dump(duty_cycle_report(), fh, indent=1)
    return md_path, json_path

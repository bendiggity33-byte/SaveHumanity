# GitHub Actions runbook

All workflows live in `.github/workflows/` with SH-suffixed filenames (directory path is platform-mandated; files keep unique IDs).

| Workflow | Schedule | What it does | Writes back |
|---|---|---|---|
| `kalshi-auth-check__sh-cb187fa33d1eea4b.yml` | daily 06:17 UTC + manual | Read-only demo auth check first; unit tests | nothing (read-only) |
| `refresh-slate__sh-edce1acb176c7ab6.yml` | hourly :23 | Re-reads official NBA traditional/opponent/advanced stats, ESPN scoreboard, NWS; injury PDF store+diff; gated rebuild inside run-cycle (freshness+provenance gates decide) | state/, reports/, dashboard/, manifest |
| `price-tracker__sh-60165116c233c250.yml` | every 5 min | Appends (epoch_sec, price USD) rows from demo public feed; ≥$0.10 jump flags with candidate-cause links; resolution tracking | price-series jsonl |
| `daily-cycle__sh-0c5b9b16dc22f8a9.yml` | daily 13:41 UTC + manual | Tests → read-only auth → gated cycle (`--live-demo`: demo orders only if auth passed + official provenance + ≥75% gates) → report/dashboard → GitHub Pages publish | state/, reports/, dashboard/ + Pages |
| `settle-ledger__sh-607184c3c507bccb.yml` | hourly :07 | Settles sealed ledger from official finals only after verified finals (stamp visible), verifies hash chain | state/, reports/, dashboard/ |

## One-time manual setup (no code changes needed)
1. Settings → Secrets → Actions: add `KALSHI_KEY_ID`, `KALSHI_PRIVATE_KEY` (demo Ed25519 pair).
2. Settings → Pages: Source = GitHub Actions (daily-cycle deploys `dashboard/`).
3. First run `kalshi-auth-check` manually; confirm `ok:true` (verifies signing string — Flagged F2). Then run `daily-cycle`.

## Failure philosophy
Every step logs and continues: a dead feed, failed auth, or push protection never stops research, tracking of other markets, or reporting. Duplicate orders are prevented three ways: gate 10, deterministic `client_order_id`, append-only trade log checked before ordering.

# NFL/NCAA feed verification — arena/9d216590

**Session:** `arena/9d216590-savehumanity`
**Coordination:** [Issue #107](https://github.com/bendiggity33-byte/SaveHumanity/issues/107)
**Scope:** branch-local, GET-only public scoreboard evidence; no canonical pipeline or execution changes.

## What this pack does

The isolated collector requests NFL, NCAA football, NCAA men's basketball, and NCAA women's basketball scoreboard JSON from the four exact ESPN HTTPS endpoints allowlisted in the module. It records:

- one parsed row per event/competition, with team names, status, scores, and period scores when supplied;
- retrieval UTC, source URL, byte count, and payload SHA-256;
- an explicit **Tier-B** provider label—ESPN is not represented as league-official;
- freshness and provenance gates that remain false without a trusted payload server timestamp and official Tier-A provenance;
- per-source errors without stopping the other leagues.

A final-looking row is only a **final candidate**. Period scores must be present, cover at least four regulation periods, and sum to both final scores. Even then, a Tier-B or synthetic row is never a verified final or settlement input.

The pack does not write a database, dashboard, ledger, master-links document, shared report, gate policy, or Kalshi order state. It places **zero orders** and has no order/cancel/portfolio-write method.

## Offline test and mock smoke

From the repository root:

```bash
python -m pytest research/arena-9d216590_official_feeds/tests/test_official_feed_research__sh-e258b63dbc39b4dd.py -q
python research/arena-9d216590_official_feeds/official_feed_research__sh-10ac657f3b790da0.py \
  --mode mock --date 20261225 \
  --output-dir /tmp/savehumanity-official-feeds-smoke
```

Mock mode uses fictional teams and rows and is always labelled `SYNTHETIC_MOCK`. It is a parser/safety test, not sports or market evidence.

## Live Actions verification

The workflow `.github/workflows/arena-9d216590-official-feeds__sh-782ba42349e556d2.yml` runs the offline tests and then opts into live GET collection. It needs no Kalshi secrets. Local sandbox egress failures are logged as environment limitations; a live claim requires the Actions result and its branch-local artifacts.

Generated filenames contain the session tag and a content SHA-256 prefix, are Windows-safe, and are recorded with hashes in a manifest. Raw payloads are not published; the snapshot retains their source URLs, sizes, and SHA-256 digests.

## Integration handoff

The integration owner must decide any Tier-A/Tier-B policy under Issue #97. This pack does not silently relax the canonical `PROVENANCE` hard gate. Official league schedule/results, team statistics, injury-PDF diffs, arena coordinates, Kalshi price/time tracking, and execution remain separate claimed or unclaimed tasks.

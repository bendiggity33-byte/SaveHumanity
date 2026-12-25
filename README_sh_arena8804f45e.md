# Session `arena/8804f45e` — self-improving gated research & demo-trading system

This session's system lives in **`sh_arena8804f45e/`** so it can coexist with
the other sessions' `savehumanity/` package on `main`. Nothing here touches
their files, their ledger, or their dashboard.

## Run it

```bash
python -m sh_arena8804f45e.pipeline      # refresh → simulate → 10 gates → demo execute → report
python -m pytest tests -q                # 112 tests
python -m tools.verify_links [--remote]  # link + manifest + secret audit
```

## What it does

Two independent estimators (pace-efficiency vs. score-distribution Monte Carlo);
their **disagreement is the headline confidence signal**, the market-weighted
blend sits underneath. Home-court advantage is **pinned** to the measured
home-win rate. Ten gates per event (sports / weather / historical), each with a
recorded reason; a trade is allowed at **≥75%**. Positions are sized by a
**1-unit confidence value-betting** rule standardised to the simulation.
Strategies are **pre-registered** before their first bet; picks are hashed into a
**tamper-evident ledger**; trades are journalled append-only and settled only
from verified finals.

## Verified live on the Kalshi demo venue

| Check | Evidence |
|---|---|
| Read-only auth | `GET /portfolio/balance` → 200 (signed path must include `/trade-api/v2`) |
| Order create (V2) | `POST /portfolio/events/orders` → 201 + `order_id` on `KXNBAGAME-26DEC27MINGSW-GSW` |
| Order cancel | `DELETE /portfolio/events/orders/{id}?market_ticker=…` → ok |
| Shard funding | `POST /portfolio/intra_exchange_instance_transfer` (amounts in **centicents**) |
| Injury feed | official NBA PDF fetched, parsed, diffed, archived |

**No strategy position was placed, and the reason is recorded:** the demo venue
returns **zero quoted markets** (4.8k–7.6k open, none with bid/ask/last), so the
price gates (edge/spread/liquidity) cannot pass. The system refuses to trade
rather than invent a price. The write path is proven with a labelled
1-contract validation order (create → cancel), excluded from P&L.

## Where to look

- `MASTER_LINKS_sh_arena8804f45e.md` — every resource for this session, link-audited.
- `reports/<hash>__trade-analysis-*.md` — primary report (reasoning per trade).
- `sh_arena8804f45e/dashboard.html` — this session's dashboard (projection and
  bet surfaces separated; gates log; injuries banner with revision + retrieval time).
- `docs/sh_arena8804f45e_{METHODOLOGY,LIMITATIONS,CHANGES}.md`.
- `FILE_MANIFEST_sh_arena8804f45e.md` — content hashes for every file.

Runtime artefacts are namespaced (`data/sh-arena8804f45e-*`) so parallel sessions
can never overwrite each other's ledger, logs or archives.

## Shared repository contract (2026-12-25 merge)

`main` also carries parallel sessions (`savehumanity/`, `src/`, `sh_030118ca/`,
`sh_c3c1f71f/`, …). This session therefore touches **only its own files**: the
`sh_arena8804f45e/` package, `data/sh-arena8804f45e-*`, `reports/h…__{trade-analysis,
price-time,state,dashboard}-*`, `docs/sh_arena8804f45e_*`, its three root documents
and its two workflows. Ownership is defined once in
`sh_arena8804f45e/scope.py` and enforced by `tests/test_no_secrets.py`,
`tests/test_scope.py` and `tools/verify_links.py`; the merge left
**zero modifications or deletions of files `main` owns**. Manifests:
`FILE_MANIFEST.md` (repo-wide, `main`'s) vs
`FILE_MANIFEST_sh_arena8804f45e.md` (this session's 58 files). Details and the
known cross-session frictions: `docs/sh_arena8804f45e_LIMITATIONS.md` §12.

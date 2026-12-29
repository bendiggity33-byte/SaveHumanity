# Demo fills verification — sh22b68fa5 (S31 evidence)

**Status: observed data, read-only, sanitized. Interpretation is partial. Handed to #102 (trade-integrity audit + read-only demo reconciliation) and to the reconciliation owners #196, #229, #282.**

## 1. Provenance — read this first

- The fetch ran as **GitHub Actions run 52246127649**. The run was triggered by a branch push (`883f64c`) before the workflow was removed. It was **not** a deliberate dispatch. It overlaps #102's scope. The workflow was removed from the branch in the follow-up commit.
- Endpoint: `GET /portfolio/fills`, paginated by cursor, through the demo REST base `https://external-api.demo.kalshi.co/trade-api/v2`. The client's `_get` choke point allows GET only. No order endpoint was called. Credentials were passed only to the run step. Nothing was printed.
- Fetched: **1,302 fills**, **1,176 distinct order IDs**, `created_time` 2026-12-14T23:38Z to 2026-12-28T07:12Z.
- Committed output: `research/arena-22b68fa5/fills_fee_check/fills_fee_check__sh22b68fa5.json`. Sanitized: no subaccount number, balance, or key material (grep-checked). The comparison was recomputed offline from the stored fields (classification v2).

## 2. Fee rule vs observed `fee_cost` (taker fills)

| Class | Fills | Meaning |
|---|---|---|
| `TAKER_MATCH` | **1,138** (97.3% of taker fills) | observed = published round-up to the centicent, `0.07·C·P·(1−P)`, exact |
| `TAKER_ONE_CENTICENT_BELOW` | **31** (2.7%) | observed = predicted − $0.0001. Every one fits ROUND_FLOOR. 18 buys and 13 sells, across 16 tickers |
| `TAKER_MISMATCH` | **0** | — |
| `MAKER_FEE_ZERO` | **133** maker fills, all $0.00 | consistent with `KXNBAGAME` = `fee_type=quadratic` on demo (#81 catalogue) |

- The 31 deviations are at most $0.0001 per fill, about $0.003 in total. They are immaterial. Their cause is **unknown**. The published "round up" rule is therefore an **upper bound within one centicent per fill**, not an exact match for every fill. The earlier "0.0866 vs 0.0867" concern was a hand-arithmetic error (see SESSION_LOG). It is not this effect.
- Fee formula verification upstream: #81 (`reports/KALSHI-PAYLOAD-FEE-SERIES-AUDIT__sh2a16c81d.md`, on main).

## 3. The DB's 10 demo orders vs Kalshi fills

Every one of the 10 `trades.source='kalshi_demo'` order IDs has at least one fill on Kalshi.

| DB id | Ticker | DB side / contracts / price | DB status | Kalshi fills (buy, taker, count, fee) |
|---|---|---|---|---|
| 1 | KXNBAGAME-26DEC25PHILAL-LAL | yes 125 @ **0.02** | closed | buy 125 @ **0.0100**, fee 0.0867 |
| 2 | KXNBAGAME-26DEC25OKCMIN-OKC | yes 6 @ 0.39 | closed | buy 6 @ 0.3900, fee 0.1000 |
| 3 | KXNBAGAME-26DEC26PHXDAL-PHX | yes 6 @ 0.36 | resting | filled 6, fee 0.0968 |
| 4 | KXNBAGAME-26DEC26MEMLAC-LAC | yes 10 @ 0.25 | resting | filled 10, fee 0.1313 |
| 5 | KXNBAGAME-26DEC26CHAATL-CHA | yes 6 @ 0.37 | resting | filled 6, fee 0.0980 |
| 6 | KXNBAGAME-26DEC27PHILAC-LAC | yes 8 @ 0.29 | resting | filled 8, fee 0.1154 |
| 7 | KXNBAGAME-26DEC27CHAMIA-CHA | yes 7 @ 0.35 | resting | filled 7, fee 0.1115 |
| 8 | KXNBAGAME-26DEC27MILORL-MIL | yes 9 @ 0.27 | resting | filled 9, fee 0.1242 |
| 9 | KXNBAGAME-26DEC27OKCHOU-OKC | yes 8 @ 0.29 | resting | filled 8, fee 0.1154 |
| 10 | KXNBAGAME-26DEC28CLEBOS-CLE | yes 11 @ 0.21 | resting | filled 11, fee 0.1278 |

**Consequences**

1. **The "8 resting demo orders" are stale status.** They are fully filled buys. The audit's "$0.9204 taker-fee exposure if filled" equals the **sum of the observed fees on these 8 fills** (0.0968 + 0.1313 + 0.0980 + 0.1154 + 0.1115 + 0.1242 + 0.1154 + 0.1278 = 0.9204). It is a realized fee, not a future exposure. Stop describing these as resting.
2. **PHILAL entry price conflict.** The DB records 0.02. Kalshi's buy fill is at 0.01, with fee 0.0867 (not 0.1715). The audit used 0.02 and is therefore wrong on the entry leg. The DB's price field may be the limit price, not the fill price. That needs confirming.
3. **PHILAL exit is not a normal exit.** The position was closed by five **sell-NO** fills at 0.99 (total 125 contracts, maker, fee 0). They belong to order `01a2afcf-5410`, which is **not** in the DB. Kalshi's sell-NO at 0.99 is economically a YES exit at 0.01. Whether it netted against the YES position needs the position endpoint. The DB's realized −1.25 and the audit's −1.5082 are **both unverified**.
4. **OKCMIN exit is not evidenced.** The fills contain no sell for `KXNBAGAME-26DEC25OKCMIN-OKC` at all. The DB's "closed, exit 0.50, +0.66" has **no Kalshi exit fill** in this data. Unverified, and possibly wrong.

## 4. Account-level scope (the bigger gap)

- Kalshi has **1,176** order IDs and **1,302** fills on this demo account in the window. Notional is about **$7,671**. Fees are about **$231**.
- **1,166** of those order IDs are not in this branch's DB (`savehumanity.db`). One of them (`01a2af1a-fc18-735a-b8c9-a9b260cfa41e`) appears in `LEDGER.jsonl` as a submission response with `fill_count 0.00`. So **1,165 appear in neither**. Across all 1,166, there are 929 tickers, 811 buy fills and 481 sell fills, and the fees come to about $231.
- The demo account is probably shared across sessions and branches, and each branch has its own DB snapshot. So "not in this DB" does not mean "bad". It does mean that **any figure built from this branch's DB covers 10 of 1,176 account orders.** Stated as account-level P&L, it would be wrong.

## 5. Not established by this data

- Current position state per market (needs `GET /portfolio/positions`, which belongs to #102 / #196).
- Settlement outcomes for any of these positions.
- Realized P&L for PHILAL or OKCMIN. Both depend on items 3 and 4 above.
- The cause of the 31 one-centicent-below fees.

## 6. Handoffs (no further live pull from this branch)

- **#102**: owns the account-level fills and positions reconciliation. This file is its input. Confirm whether run 52246127649 overlaps your fetch, and take ownership of the raw data.
- **#196 / #229 / #282**: the 8 "resting" DB rows are filled on Kalshi. Their "8 vs 4 resting" framing needs replacing with fill-level evidence. Also check the PHILAL price and exit semantics.
- **#81**: fee rule holds on 1,138 of 1,169 taker fills exactly. Maker fees are zero on demo for the 133 maker fills observed. The 31 one-centicent-below fills are new evidence for your H3 rounding item.
- **#122 / #123**: account-level fills (1,166 orders outside the DB) are a ledger-completeness issue. Route it to the ledger owners.

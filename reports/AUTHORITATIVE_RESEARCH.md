# SaveHumanity — authoritative research report

> Single source of truth, regenerated read-only from the canonical DB by `python3 -m savehumanity.authoritative_report`. Older session reports remain as dated history; quote THIS page. Hypothetical (counterfactual/backtest) profitability is never actual trading profitability.

## The three ROI books (never blended)

| book | n | events | stake $ | net PnL $ | ROI (net) |
|---|---:|---:|---:|---:|---:|
| ACTUAL demo account | 5 | 4 | 14.71 | 5.2 | 0.3535 |
| COUNTERFACTUAL signals | 63 | 16 | 32.6524 | -1.6524 | -0.0506 |
| BACKTEST emitting config | 2 | 2 | 0.793 | 0.207 | 0.261 |
- Demo book fees $0.75 ({'recorded_fee_usd': 0, 'estimated_no_record': 5}); max drawdown $2.42; fills UNVERIFIED_LOCAL_LIMIT_PRICE (fills API unreachable from sandbox).
- Open sent exposure $92.22; trade buckets: open_filled_assumed=17, open_resting=10, settled_realized=5.
- Discrepancies found: **13** (see reconciliation.py render for the full list; headline counts in checkpoint doc).

## Independent model vs market (identical outcomes/timestamps)

Scored 63 resolved signals over 16 unique events. Schema v2 independence columns present in DB: False.

| source | n | events | Brier | log-loss | ECE | accuracy |
|---|---:|---:|---:|---:|---:|---:|
| estimator_a | 0 | 0 | — | — | — | — |
| estimator_b | 0 | 0 | — | — | — | — |
| estimator_c | 0 | 0 | — | — | — | — |
| independent_model | 0 | 0 | — | — | — | — |
| blended_final | 63 | 16 | 0.20688 | 0.60409 | 0.18426 | 0.6667 |
| market_prob | 63 | 16 | 0.21207 | 0.60891 | 0.12508 | 0.6825 |

Paired ΔBrier vs market (event-cluster bootstrap, 95% CI):

- estimator_a: Δ=— CI [—, —] n=0 events=0 beats-market=—
- estimator_b: Δ=— CI [—, —] n=0 events=0 beats-market=—
- estimator_c: Δ=— CI [—, —] n=0 events=0 beats-market=—
- independent_model: Δ=— CI [—, —] n=0 events=0 beats-market=—
- blended_final: Δ=-0.005196 CI [-0.050143, 0.03392] n=63 events=16 beats-market=False

## Realized gate tournament (k=1..10, OOS-ranked) — top 15 by holdout

Ranked by chronological event-holdout ROI only when the holdout has >=5 events; otherwise unranked (INSUFFICIENT_OOS). Full table in the JSON payload.

| rank | config | bets | events | ROI net | ROI CI | OOS bets/events | OOS ROI |
|---:|---|---:|---:|---:|---|---:|---:|
| 1 | k>=1|prov+risk (current) | 12 | 12 | 0.3414 | [-0.46408,1.119243] | 6/6 | 0.6247 |
| 2 | k>=2|prov+risk (current) | 12 | 12 | 0.3414 | [-0.46408,1.119243] | 6/6 | 0.6247 |
| 3 | k>=3|prov+risk (current) | 12 | 12 | 0.3414 | [-0.46408,1.119243] | 6/6 | 0.6247 |
| 4 | k>=4|prov+risk (current) | 12 | 12 | 0.3414 | [-0.46408,1.119243] | 6/6 | 0.6247 |
| 5 | k>=5|prov+risk (current) | 12 | 12 | 0.3414 | [-0.46408,1.119243] | 6/6 | 0.6247 |
| 6 | k>=6|prov+risk (current) | 12 | 12 | 0.3414 | [-0.46408,1.119243] | 6/6 | 0.6247 |
| 7 | k>=7|prov+risk (current) | 12 | 12 | 0.3414 | [-0.46408,1.119243] | 6/6 | 0.6247 |
| 8 | k>=8|prov+risk (current) | 12 | 12 | 0.3414 | [-0.46408,1.119243] | 6/6 | 0.6247 |
| 9 | ablation drop agreement (k>=8 prov+risk) | 12 | 12 | 0.3414 | [-0.46408,1.119243] | 6/6 | 0.6247 |
| 10 | ablation drop liquidity (k>=8 prov+risk) | 12 | 12 | 0.3414 | [-0.46408,1.119243] | 6/6 | 0.6247 |
| 11 | k>=8|none (research) | 25 | 14 | 0.0549 | [-0.460458,0.654533] | 15/7 | 0.0125 |
| 12 | k>=7|none (research) | 53 | 16 | -0.0807 | [-0.219687,0.080489] | 29/8 | -0.0238 |
| 13 | k>=1|none (research) | 63 | 16 | -0.0506 | [-0.055402,-0.046068] | 36/8 | -0.053 |
| 14 | k>=2|none (research) | 63 | 16 | -0.0506 | [-0.055402,-0.046068] | 36/8 | -0.053 |
| 15 | k>=3|none (research) | 63 | 16 | -0.0506 | [-0.055402,-0.046068] | 36/8 | -0.053 |

## Data coverage by category

SUFFICIENT = ≥30 resolved signals and ≥20 unique events; DIRECTIONAL = ≥10 resolved signals; else INSUFFICIENT_DATA / NO_MODEL_SIGNALS. Nothing here is synthetic.

| category | markets | resolutions | signals | resolved | events | status |
|---|---:|---:|---:|---:|---:|---|
| NBA | 26725 | 83 | 319 | 63 | 16 | DIRECTIONAL |
| Baseball | 151 | 0 | 0 | 0 | 0 | NO_MODEL_SIGNALS |
| Commodities | 1086 | 0 | 0 | 0 | 0 | NO_MODEL_SIGNALS |
| Cricket | 70 | 0 | 0 | 0 | 0 | NO_MODEL_SIGNALS |
| Crypto | 6916 | 0 | 0 | 0 | 0 | NO_MODEL_SIGNALS |
| Culture | 381 | 0 | 0 | 0 | 0 | NO_MODEL_SIGNALS |
| Economics | 7940 | 360 | 0 | 0 | 0 | NO_MODEL_SIGNALS |
| Esports | 3507 | 62 | 0 | 0 | 0 | NO_MODEL_SIGNALS |
| Finance | 6018 | 0 | 0 | 0 | 0 | NO_MODEL_SIGNALS |
| Intl Basketball | 1563 | 0 | 0 | 0 | 0 | NO_MODEL_SIGNALS |
| Intl Hockey | 104 | 0 | 0 | 0 | 0 | NO_MODEL_SIGNALS |
| Mentions | 45 | 0 | 0 | 0 | 0 | NO_MODEL_SIGNALS |
| Multivariate (MVE) | 1959 | 0 | 0 | 0 | 0 | NO_MODEL_SIGNALS |
| NCAA Football | 2059 | 14 | 0 | 0 | 0 | NO_MODEL_SIGNALS |
| NCAA Men's Basketball | 4884 | 48 | 16 | 0 | 0 | INSUFFICIENT_DATA |
| NCAA Women's Basketball | 2440 | 48 | 0 | 0 | 0 | NO_MODEL_SIGNALS |
| NFL | 13631 | 45 | 16 | 0 | 0 | INSUFFICIENT_DATA |
| NHL | 3643 | 4 | 0 | 0 | 0 | NO_MODEL_SIGNALS |
| Other | 5274 | 6 | 0 | 0 | 0 | NO_MODEL_SIGNALS |
| Perps/Futures | 39 | 3 | 0 | 0 | 0 | NO_MODEL_SIGNALS |
| Politics | 57 | 0 | 0 | 0 | 0 | NO_MODEL_SIGNALS |
| Soccer | 2379 | 0 | 0 | 0 | 0 | NO_MODEL_SIGNALS |
| Tech/Science | 18 | 0 | 0 | 0 | 0 | NO_MODEL_SIGNALS |
| Tennis | 218 | 0 | 0 | 0 | 0 | NO_MODEL_SIGNALS |
| Weather | 1329 | 0 | 0 | 0 | 0 | NO_MODEL_SIGNALS |

## How to reproduce

```bash
python3 -m savehumanity.probability_audit --db data/savehumanity.db
python3 -m savehumanity.reconciliation --db data/savehumanity.db
python3 -m savehumanity.authoritative_report --db data/savehumanity.db \
    --out-md reports/AUTHORITATIVE_RESEARCH.md \
    --out-json data/authoritative_latest.json
```


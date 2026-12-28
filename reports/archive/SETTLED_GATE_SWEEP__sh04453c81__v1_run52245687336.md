# Settled-market gate sweep — pre-registered analysis (issue #280)

_Generated 2026-12-28T07:31:13Z · prereg `strategies_prereg/PREREG_sh04453c81_settled_gate_sweep.json` (file sha256 `73809d041cf3f3258dc50683badb5a91da0fb464539ce5a94ad9b656dc864f99`)_

**Venue:** Kalshi DEMO public market data only (GET). **Stake:** 1 contract per trade, gross of fees. **Split:** chronological 60/40 by close time; TEST is the single out-of-sample result.

## 1. Data coverage (primary horizon 60 min)

- Universe (settled binary, decided, two-sided entry quote, life ≥ 2× horizon): **604** markets
- TRAIN n=362 (['2026-12-28', '2026-12-28']) · TEST n=242 (['2026-12-28', '2026-12-28'])
- Exclusions: `{"entry:no_candle_before_horizon": 3, "entry:not_two_sided_at_entry": 2062, "market_life_under_2x_horizon": 331}`

## 2. Calibration of entry mids (H1, H3)

- Brier(entry mid) = **0.1285** vs naive 0.5 baseline 0.2500 (n=604)

| Bin | n | mean mid | YES rate | 95% Wilson CI | flag |
|---|---:|---:|---:|---|---|
| [0.0,0.1) | 199 | 0.0437 | 0.0302 | [0.0139, 0.0642] |  |
| [0.1,0.2) | 98 | 0.1434 | 0.1327 | [0.0792, 0.2138] |  |
| [0.2,0.3) | 54 | 0.2468 | 0.2963 | [0.1914, 0.4283] |  |
| [0.3,0.4) | 48 | 0.3493 | 0.2917 | [0.1824, 0.4318] |  |
| [0.4,0.5) | 28 | 0.4486 | 0.3571 | [0.2071, 0.5417] |  |
| [0.5,0.6) | 42 | 0.5458 | 0.5000 | [0.3553, 0.6447] |  |
| [0.6,0.7) | 27 | 0.6498 | 0.4815 | [0.3074, 0.6601] |  |
| [0.7,0.8) | 29 | 0.7548 | 0.7241 | [0.5428, 0.8530] |  |
| [0.8,0.9) | 31 | 0.8521 | 0.8065 | [0.6372, 0.9081] |  |
| [0.9,1.0) | 48 | 0.9502 | 0.8958 | [0.7783, 0.9547] |  |

- Longshot band [0.03, 0.15] (H2): n=199, YES rate 0.0503 vs mean mid 0.0756, Wilson CI 0.0275–0.0900

### Horizon comparison (H3)

| Horizon (min) | universe n | Brier(entry mid) | naive 0.5 |
|---:|---:|---:|---:|
| 15 | 114 | 0.1746 | 0.2500 |
| 60 | 604 | 0.1285 | 0.2500 |
| 1440 | 12 | 0.1469 | 0.2500 |

_Caveat: horizons use different universes (different life and two-sided requirements), so H3 is descriptive._

## 3. Verdicts (primary horizon, TEST, 20 configurations)

SUPPORTED requires: bootstrap lower bound at the Bonferroni level (α/20) > 0, n_test ≥ 200, mean > 0 in both TEST halves.

| Strategy | Gates k | n test | mean return | Bonferroni lower | half means | verdict |
|---|---:|---:|---:|---:|---|---|
| S0_always_yes_control | 0 | 242 | -0.2295 | -0.6379 | -0.4770 / 0.0181 | **NOT SUPPORTED** |
| S0_always_yes_control | 1 | 222 | -0.1949 | -0.6854 | -0.4997 / 0.1098 | **NOT SUPPORTED** |
| S0_always_yes_control | 2 | 222 | -0.1949 | -0.6854 | -0.4997 / 0.1098 | **NOT SUPPORTED** |
| S0_always_yes_control | 3 | 175 | -0.3588 | -0.6935 | -0.4439 / -0.2748 | **NOT SUPPORTED** |
| S0_always_yes_control | 4 | 166 | -0.4021 | -0.7124 | -0.4171 / -0.3871 | **NOT SUPPORTED** |
| S1_longshot_fade | 0 | 92 | 0.0193 | -0.0736 | 0.0411 / -0.0024 | **NOT SUPPORTED** |
| S1_longshot_fade | 1 | 86 | 0.0196 | -0.0629 | 0.0425 / -0.0032 | **NOT SUPPORTED** |
| S1_longshot_fade | 2 | 86 | 0.0196 | -0.0629 | 0.0425 / -0.0032 | **NOT SUPPORTED** |
| S1_longshot_fade | 3 | 52 | 0.0342 | -0.0936 | 0.0532 / 0.0152 | **NOT SUPPORTED** |
| S1_longshot_fade | 4 | 52 | 0.0342 | -0.0936 | 0.0532 / 0.0152 | **NOT SUPPORTED** |
| S2_favorite_follow | 0 | 14 | -0.0023 | -0.3151 | -0.0814 / 0.0768 | **NOT SUPPORTED** |
| S2_favorite_follow | 1 | 13 | -0.0033 | -0.3309 | -0.1020 / 0.0813 | **NOT SUPPORTED** |
| S2_favorite_follow | 2 | 13 | -0.0033 | -0.3309 | -0.1020 / 0.0813 | **NOT SUPPORTED** |
| S2_favorite_follow | 3 | 9 | -0.0185 | -0.5141 | -0.1658 / 0.0993 | **NOT SUPPORTED** |
| S2_favorite_follow | 4 | 9 | -0.0185 | -0.5141 | -0.1658 / 0.0993 | **NOT SUPPORTED** |
| S3_calibration_gap | 0 | 62 | -0.0436 | -0.4807 | -0.2622 / 0.1750 | **NOT SUPPORTED** |
| S3_calibration_gap | 1 | 60 | -0.0117 | -0.4999 | -0.0789 / 0.0554 | **NOT SUPPORTED** |
| S3_calibration_gap | 2 | 60 | -0.0117 | -0.4999 | -0.0789 / 0.0554 | **NOT SUPPORTED** |
| S3_calibration_gap | 3 | 53 | 0.1188 | -0.3584 | 0.1103 / 0.1269 | **NOT SUPPORTED** |
| S3_calibration_gap | 4 | 49 | 0.0931 | -0.3685 | 0.1514 / 0.0372 | **NOT SUPPORTED** |

**Supported configurations: 0 of 20.**

## 4. Sweep detail (primary horizon)

| Strategy | k | TRAIN n | TRAIN mean | TEST n | TEST win rate | TEST mean return | 95% CI | net/contract | max DD/contract | break-even fee/contract |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|
| S0_always_yes_control | 0 | 362 | -0.1951 | 242 | 21.1% | -0.2295 | [-0.5565, 0.1898] | -0.0952 | -23.8400 | -0.0952 |
| S0_always_yes_control | 1 | 331 | -0.2434 | 222 | 21.6% | -0.1949 | [-0.5399, 0.2250] | -0.0744 | -17.3200 | -0.0744 |
| S0_always_yes_control | 2 | 331 | -0.2434 | 222 | 21.6% | -0.1949 | [-0.5399, 0.2250] | -0.0744 | -17.3200 | -0.0744 |
| S0_always_yes_control | 3 | 261 | -0.2269 | 175 | 21.7% | -0.3588 | [-0.5767, -0.1064] | -0.0998 | -18.2700 | -0.0998 |
| S0_always_yes_control | 4 | 257 | -0.2392 | 166 | 20.5% | -0.4021 | [-0.6297, -0.1418] | -0.1023 | -17.7900 | -0.1023 |
| S1_longshot_fade | 0 | 107 | 0.0147 | 92 | 95.7% | 0.0193 | [-0.0298, 0.0588] | 0.0175 | -2.7900 | 0.0175 |
| S1_longshot_fade | 1 | 97 | 0.0434 | 86 | 95.3% | 0.0196 | [-0.0336, 0.0611] | 0.0177 | -2.7900 | 0.0177 |
| S1_longshot_fade | 2 | 97 | 0.0434 | 86 | 95.3% | 0.0196 | [-0.0336, 0.0611] | 0.0177 | -2.7900 | 0.0177 |
| S1_longshot_fade | 3 | 67 | 0.0498 | 52 | 94.2% | 0.0342 | [-0.0485, 0.0977] | 0.0310 | -1.8200 | 0.0310 |
| S1_longshot_fade | 4 | 67 | 0.0498 | 52 | 94.2% | 0.0342 | [-0.0485, 0.0977] | 0.0310 | -1.8200 | 0.0310 |
| S2_favorite_follow | 0 | 38 | -0.0314 | 14 | 92.9% | -0.0023 | [-0.1666, 0.0919] | -0.0021 | -0.9100 | -0.0021 |
| S2_favorite_follow | 1 | 34 | -0.0394 | 13 | 92.3% | -0.0033 | [-0.1800, 0.0975] | -0.0031 | -0.9100 | -0.0031 |
| S2_favorite_follow | 2 | 34 | -0.0394 | 13 | 92.3% | -0.0033 | [-0.1800, 0.0975] | -0.0031 | -0.9100 | -0.0031 |
| S2_favorite_follow | 3 | 26 | 0.0178 | 9 | 88.9% | -0.0185 | [-0.2723, 0.1175] | -0.0178 | -0.9100 | -0.0178 |
| S2_favorite_follow | 4 | 26 | 0.0178 | 9 | 88.9% | -0.0185 | [-0.2723, 0.1175] | -0.0178 | -0.9100 | -0.0178 |
| S3_calibration_gap | 0 | 85 | 0.6078 | 62 | 51.6% | -0.0436 | [-0.3448, 0.2727] | 0.0106 | -2.0300 | 0.0106 |
| S3_calibration_gap | 1 | 82 | 0.6667 | 60 | 53.3% | -0.0117 | [-0.3160, 0.3108] | 0.0162 | -1.8900 | 0.0162 |
| S3_calibration_gap | 2 | 82 | 0.6667 | 60 | 53.3% | -0.0117 | [-0.3160, 0.3108] | 0.0162 | -1.8900 | 0.0162 |
| S3_calibration_gap | 3 | 68 | 0.1520 | 53 | 60.4% | 0.1188 | [-0.1913, 0.4767] | 0.0225 | -1.8000 | 0.0225 |
| S3_calibration_gap | 4 | 68 | 0.1520 | 49 | 59.2% | 0.0931 | [-0.2393, 0.4577] | 0.0055 | -1.8000 | 0.0055 |

## 5. H4 gate monotonicity (descriptive, TEST mean return by k = 0..4)

- S0_always_yes_control: [-0.2295, -0.1949, -0.1949, -0.3588, -0.4021] · non-decreasing: **False**
- S1_longshot_fade: [0.0193, 0.0196, 0.0196, 0.0342, 0.0342] · non-decreasing: **True**
- S2_favorite_follow: [-0.0023, -0.0033, -0.0033, -0.0185, -0.0185] · non-decreasing: **False**
- S3_calibration_gap: [-0.0436, -0.0117, -0.0117, 0.1188, 0.0931] · non-decreasing: **False**

## 6. Hypotheses status

- H1 calibration: see bins flags in §2.
- H2 longshot bias: see the longshot band in §2 and S1 rows in §3.
- H3 horizon: see §2 horizon table (descriptive).
- H4 gate count: see §5.
- H5 base rate: see S0 rows in §3 (control).

## 7. Limitations (pre-registered, plus data-run notes)

- DEMO venue only; results describe the DEMO book, not production Kalshi.
- Fees excluded. Read `break_even_fee_per_contract`, not an assumed fee.
- Candle granularity differs by market life (1-minute vs 60-minute); see `candle_period_min` in the entries file.
- The sample is checkpointed and capped per run, ordered most recent close first. Early results are not a random sample of all settled markets.
- Zero-volume markets are not candle-sampled (they have no quotes and would be excluded at the entry rule anyway).
- No strategy in this file is a recommendation. Results are research evidence only.


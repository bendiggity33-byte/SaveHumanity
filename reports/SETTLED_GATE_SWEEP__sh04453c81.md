# Settled-market gate sweep — pre-registered analysis (issue #280)

_Generated 2026-12-28T08:12:49Z · prereg `strategies_prereg/PREREG_sh04453c81_settled_gate_sweep.json` (file sha256 `73809d041cf3f3258dc50683badb5a91da0fb464539ce5a94ad9b656dc864f99`)_

**Venue:** Kalshi DEMO public market data only (GET). **Stake:** 1 contract per trade, gross of fees. **Split:** chronological 60/40 by close time; TEST is the single out-of-sample result.

## 1. Data coverage (primary horizon 60 min)

- Universe (settled binary, decided, two-sided entry quote, life ≥ 2× horizon): **1307** markets
- TRAIN n=784 (['2026-12-19', '2026-12-28']) · TEST n=523 (['2026-12-28', '2026-12-28'])
- Universe by sampler version: `{"v1_recent_first": 604, "v2_volume_desc": 703}` (v1 = recent-first, v2 = volume-first; see addendum)
- Exclusions: `{"entry:no_candle_before_horizon": 3, "entry:not_two_sided_at_entry": 2643, "market_life_under_2x_horizon": 332}`

### Base rates of traded settled markets (descriptive, not a strategy)

Decided, traded (volume > 0) settled markets persisted in the snapshot: **93254**. Untraded markets are counted in the run log, not here.

| Category | n | YES | YES rate | 95% Wilson CI |
|---|---:|---:|---:|---|
| unknown | 48616 | 17339 | 0.3567 | [0.3524, 0.3609] |
| Sports | 28190 | 9521 | 0.3377 | [0.3322, 0.3433] |
| Crypto | 9758 | 3340 | 0.3423 | [0.3329, 0.3518] |
| Climate and Weather | 2031 | 580 | 0.2856 | [0.2663, 0.3056] |
| Financials | 1768 | 1123 | 0.6352 | [0.6125, 0.6573] |
| Science and Technology | 1756 | 1412 | 0.8041 | [0.7849, 0.8220] |
| Commodities | 686 | 291 | 0.4242 | [0.3877, 0.4615] |
| Test | 234 | 124 | 0.5299 | [0.4660, 0.5929] |
| Economics | 136 | 53 | 0.3897 | [0.3118, 0.4736] |
| Politics | 74 | 18 | 0.2432 | [0.1598, 0.3521] |
| Entertainment | 5 | 0 | 0.0000 | [0.0000, 0.4345] |

Top series by traded count:

| Series | n | YES rate | 95% Wilson CI |
|---|---:|---:|---|
| KXMVECROSSCATEGORY | 29241 | 0.2078 | [0.2032, 0.2125] |
| KXMVEONEMISS | 19127 | 0.5853 | [0.5783, 0.5923] |
| KXNBASPREAD | 2569 | 0.2507 | [0.2343, 0.2678] |
| KXNBATOTAL | 2297 | 0.4776 | [0.4572, 0.4980] |
| KXBTCD | 2293 | 0.0000 | [0.0000, 0.0017] |
| KXNBAPTS | 2179 | 0.3575 | [0.3376, 0.3779] |
| KXNFLRECYDS | 1928 | 0.3179 | [0.2975, 0.3391] |
| KXQUICKSETTLE | 1755 | 0.8051 | [0.7859, 0.8230] |
| KXNCAAMBTOTAL | 1650 | 0.5115 | [0.4874, 0.5356] |
| KXNFLREC | 1393 | 0.2793 | [0.2563, 0.3034] |
| KXNCAAMBSPREAD | 1297 | 0.3007 | [0.2764, 0.3262] |
| KXINXU | 1200 | 0.6867 | [0.6599, 0.7123] |
| KXBTC15M | 962 | 0.5083 | [0.4768, 0.5398] |
| KXSOL15M | 931 | 0.5166 | [0.4845, 0.5486] |
| KXETH15M | 910 | 0.5297 | [0.4972, 0.5619] |
| KXNFLRSHYDS | 842 | 0.3314 | [0.3004, 0.3639] |
| KXXRP15M | 839 | 0.5161 | [0.4823, 0.5498] |
| KXNFLTD | 808 | 0.0780 | [0.0614, 0.0985] |
| KXNBA3PT | 762 | 0.2953 | [0.2640, 0.3286] |
| KXDOGE15M | 716 | 0.4958 | [0.4593, 0.5324] |

## 2. Calibration of entry mids (H1, H3)

- Brier(entry mid) = **0.1373** vs naive 0.5 baseline 0.2500 (n=1307)

| Bin | n | mean mid | YES rate | 95% Wilson CI | flag |
|---|---:|---:|---:|---|---|
| [0.0,0.1) | 506 | 0.0415 | 0.0316 | [0.0196, 0.0507] |  |
| [0.1,0.2) | 169 | 0.1437 | 0.1361 | [0.0924, 0.1959] |  |
| [0.2,0.3) | 97 | 0.2473 | 0.3093 | [0.2260, 0.4070] |  |
| [0.3,0.4) | 80 | 0.3482 | 0.3375 | [0.2435, 0.4464] |  |
| [0.4,0.5) | 62 | 0.4474 | 0.4355 | [0.3194, 0.5591] |  |
| [0.5,0.6) | 76 | 0.5444 | 0.4737 | [0.3654, 0.5845] |  |
| [0.6,0.7) | 60 | 0.6444 | 0.5000 | [0.3774, 0.6226] | yes_rate_below_CI |
| [0.7,0.8) | 59 | 0.7564 | 0.7458 | [0.6220, 0.8394] |  |
| [0.8,0.9) | 66 | 0.8577 | 0.7273 | [0.6096, 0.8200] | yes_rate_below_CI |
| [0.9,1.0) | 132 | 0.9547 | 0.7576 | [0.6779, 0.8227] | yes_rate_below_CI |

- Longshot band [0.03, 0.15] (H2): n=399, YES rate 0.0576 vs mean mid 0.0738, Wilson CI 0.0387–0.0850

### Horizon comparison (H3)

| Horizon (min) | universe n | Brier(entry mid) | naive 0.5 |
|---:|---:|---:|---:|
| 15 | 300 | 0.1900 | 0.2500 |
| 60 | 1307 | 0.1373 | 0.2500 |
| 1440 | 777 | 0.1299 | 0.2500 |

_Caveat: horizons use different universes (different life and two-sided requirements), so H3 is descriptive._

## 3. Verdicts (primary horizon, TEST, 20 configurations)

SUPPORTED requires: bootstrap lower bound at the Bonferroni level (α/20) > 0, n_test ≥ 200, mean > 0 in both TEST halves.

| Strategy | Gates k | n test | mean return | Bonferroni lower | half means | verdict |
|---|---:|---:|---:|---:|---|---|
| S0_always_yes_control | 0 | 523 | -0.2970 | -0.5688 | -0.3311 / -0.2630 | **NOT SUPPORTED** |
| S0_always_yes_control | 1 | 474 | -0.3202 | -0.5660 | -0.4171 / -0.2233 | **NOT SUPPORTED** |
| S0_always_yes_control | 2 | 474 | -0.3202 | -0.5660 | -0.4171 / -0.2233 | **NOT SUPPORTED** |
| S0_always_yes_control | 3 | 381 | -0.3531 | -0.5565 | -0.3162 / -0.3899 | **NOT SUPPORTED** |
| S0_always_yes_control | 4 | 369 | -0.3841 | -0.5831 | -0.3348 / -0.4332 | **NOT SUPPORTED** |
| S1_longshot_fade | 0 | 181 | 0.0167 | -0.0351 | 0.0153 / 0.0181 | **NOT SUPPORTED** |
| S1_longshot_fade | 1 | 165 | 0.0338 | -0.0242 | 0.0514 / 0.0163 | **NOT SUPPORTED** |
| S1_longshot_fade | 2 | 165 | 0.0338 | -0.0242 | 0.0514 / 0.0163 | **NOT SUPPORTED** |
| S1_longshot_fade | 3 | 105 | 0.0468 | -0.0406 | 0.0590 / 0.0348 | **NOT SUPPORTED** |
| S1_longshot_fade | 4 | 105 | 0.0468 | -0.0406 | 0.0590 / 0.0348 | **NOT SUPPORTED** |
| S2_favorite_follow | 0 | 42 | 0.0010 | -0.1339 | 0.0824 / -0.0803 | **NOT SUPPORTED** |
| S2_favorite_follow | 1 | 38 | -0.0027 | -0.1679 | 0.0849 / -0.0903 | **NOT SUPPORTED** |
| S2_favorite_follow | 2 | 38 | -0.0027 | -0.1679 | 0.0849 / -0.0903 | **NOT SUPPORTED** |
| S2_favorite_follow | 3 | 29 | -0.0139 | -0.2383 | 0.1026 / -0.1227 | **NOT SUPPORTED** |
| S2_favorite_follow | 4 | 29 | -0.0139 | -0.2383 | 0.1026 / -0.1227 | **NOT SUPPORTED** |
| S3_calibration_gap | 0 | 218 | -0.0505 | -0.3704 | -0.3121 / 0.2112 | **NOT SUPPORTED** |
| S3_calibration_gap | 1 | 205 | -0.0187 | -0.3410 | -0.2956 / 0.2555 | **NOT SUPPORTED** |
| S3_calibration_gap | 2 | 205 | -0.0187 | -0.3410 | -0.2956 / 0.2555 | **NOT SUPPORTED** |
| S3_calibration_gap | 3 | 192 | 0.0477 | -0.3058 | -0.2516 / 0.3470 | **NOT SUPPORTED** |
| S3_calibration_gap | 4 | 187 | 0.0376 | -0.3179 | -0.2489 / 0.3210 | **NOT SUPPORTED** |

**Supported configurations: 0 of 20.**

## 4. Sweep detail (primary horizon)

| Strategy | k | TRAIN n | TRAIN mean | TEST n | TEST win rate | TEST mean return | 95% CI | net/contract | max DD/contract | break-even fee/contract |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|
| S0_always_yes_control | 0 | 784 | -0.1826 | 523 | 27.5% | -0.2970 | [-0.4709, -0.0867] | -0.0606 | -37.3600 | -0.0606 |
| S0_always_yes_control | 1 | 771 | -0.1941 | 474 | 27.0% | -0.3202 | [-0.5003, -0.0890] | -0.0533 | -30.7200 | -0.0533 |
| S0_always_yes_control | 2 | 771 | -0.1941 | 474 | 27.0% | -0.3202 | [-0.5003, -0.0890] | -0.0533 | -30.7200 | -0.0533 |
| S0_always_yes_control | 3 | 510 | -0.0255 | 381 | 28.6% | -0.3531 | [-0.4835, -0.2127] | -0.0665 | -30.9700 | -0.0665 |
| S0_always_yes_control | 4 | 509 | -0.0236 | 369 | 28.2% | -0.3841 | [-0.5078, -0.2405] | -0.0686 | -31.2800 | -0.0686 |
| S1_longshot_fade | 0 | 218 | 0.0004 | 181 | 95.0% | 0.0167 | [-0.0176, 0.0490] | 0.0146 | -2.7900 | 0.0146 |
| S1_longshot_fade | 1 | 210 | 0.0032 | 165 | 96.4% | 0.0338 | [0.0016, 0.0611] | 0.0311 | -2.7900 | 0.0311 |
| S1_longshot_fade | 2 | 210 | 0.0032 | 165 | 96.4% | 0.0338 | [0.0016, 0.0611] | 0.0311 | -2.7900 | 0.0311 |
| S1_longshot_fade | 3 | 134 | 0.0097 | 105 | 95.2% | 0.0468 | [-0.0031, 0.0881] | 0.0428 | -1.8200 | 0.0428 |
| S1_longshot_fade | 4 | 134 | 0.0097 | 105 | 95.2% | 0.0468 | [-0.0031, 0.0881] | 0.0428 | -1.8200 | 0.0428 |
| S2_favorite_follow | 0 | 86 | -0.1215 | 42 | 92.9% | 0.0010 | [-0.0868, 0.0781] | 0.0031 | -2.0100 | 0.0031 |
| S2_favorite_follow | 1 | 85 | -0.1230 | 38 | 92.1% | -0.0027 | [-0.1018, 0.0841] | -0.0003 | -2.0200 | -0.0003 |
| S2_favorite_follow | 2 | 85 | -0.1230 | 38 | 92.1% | -0.0027 | [-0.1018, 0.0841] | -0.0003 | -2.0200 | -0.0003 |
| S2_favorite_follow | 3 | 57 | -0.0917 | 29 | 89.7% | -0.0139 | [-0.1609, 0.0974] | -0.0103 | -2.0600 | -0.0103 |
| S2_favorite_follow | 4 | 57 | -0.0917 | 29 | 89.7% | -0.0139 | [-0.1609, 0.0974] | -0.0103 | -2.0600 | -0.0103 |
| S3_calibration_gap | 0 | 333 | 3.3677 | 218 | 32.6% | -0.0505 | [-0.2647, 0.1612] | 0.0172 | -6.1900 | 0.0172 |
| S3_calibration_gap | 1 | 330 | 3.3999 | 205 | 33.7% | -0.0187 | [-0.2423, 0.2167] | 0.0246 | -5.6800 | 0.0246 |
| S3_calibration_gap | 2 | 330 | 3.3999 | 205 | 33.7% | -0.0187 | [-0.2423, 0.2167] | 0.0246 | -5.6800 | 0.0246 |
| S3_calibration_gap | 3 | 282 | 0.6913 | 192 | 35.9% | 0.0477 | [-0.1926, 0.3019] | 0.0284 | -5.6800 | 0.0284 |
| S3_calibration_gap | 4 | 282 | 0.6913 | 187 | 35.3% | 0.0376 | [-0.1961, 0.2902] | 0.0257 | -5.6800 | 0.0257 |

## 5. H4 gate monotonicity (descriptive, TEST mean return by k = 0..4)

- S0_always_yes_control: [-0.2970, -0.3202, -0.3202, -0.3531, -0.3841] · non-decreasing: **False**
- S1_longshot_fade: [0.0167, 0.0338, 0.0338, 0.0468, 0.0468] · non-decreasing: **True**
- S2_favorite_follow: [0.0010, -0.0027, -0.0027, -0.0139, -0.0139] · non-decreasing: **False**
- S3_calibration_gap: [-0.0505, -0.0187, -0.0187, 0.0477, 0.0376] · non-decreasing: **False**

## 6. Hypotheses status (computed from the tests above)

- **H1 calibration (entry mids inside Wilson CIs):** REJECTED in 3 bin(s): [0.6,0.7), [0.8,0.9), [0.9,1.0). Bins with a flag are listed in §2.
- **H2 longshot overpricing (YES resolves less often than priced in [0.03, 0.15]):** NOT established — YES rate 0.0576 vs mean mid 0.0738, CI [0.0387, 0.0850], n=399.
- **H3 horizon (Brier 15m < 60m < 1440m):** NOT consistent with the predicted ordering (descriptive: universes differ) — 15m 0.1900, 60m 0.1373, 1440m 0.1299.
- **H4 gate count (test mean non-decreasing in k):** non-decreasing for S1_longshot_fade; the other strategies are not monotone in k.
- **H5 base rate (always-YES control has zero mean return):** REJECTED — the control's 95% CI excludes zero; mean -0.2970, CI [-0.4709, -0.0867], n=523.

## 7. Limitations (pre-registered, plus data-run notes)

- DEMO venue only; results describe the DEMO book, not production Kalshi.
- Fees excluded. Read `break_even_fee_per_contract` and `mean_net_per_contract`, not an assumed fee.
- `mean_return` is (payout − cost)/cost, which is unbounded for cheap contracts. Cells with a very low entry cost (no price floor below k=3) can show very large ratios (e.g. the S3 TRAIN cell). Compare cells on net per contract and drawdown too.
- Candle granularity differs by market life (1-minute vs 60-minute); see `candle_period_min` in the entries file.
- Sampling: v1 (recent-first, archived as run 52245687336) then v2 (volume-first, addendum). The universe pools both; §1 reports the split by sampler version. A v2 result describes the high-volume segment, not thin markets.
- The snapshot keeps traded rows only; untraded markets are counted in the run log (`run_listed_*`), not in these tables.
- Listing caps (1,000 market pages and 1,000 event pages) may still truncate the listing. The flags are in the run log.
- Zero-volume markets are not candle-sampled (they have no quotes and would be excluded at the entry rule anyway).
- No strategy in this file is a recommendation. Results are research evidence only.


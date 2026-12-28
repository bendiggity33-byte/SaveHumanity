# Settled-market gate sweep — pre-registered analysis (issue #280)

_Generated 2026-12-28T09:17:13Z · prereg `strategies_prereg/PREREG_sh04453c81_settled_gate_sweep.json` (file sha256 `73809d041cf3f3258dc50683badb5a91da0fb464539ce5a94ad9b656dc864f99`)_

**Venue:** Kalshi DEMO public market data only (GET). **Stake:** 1 contract per trade, gross of fees. **Split:** chronological 60/40 by close time; TEST is the single out-of-sample result.

## 1. Data coverage (primary horizon 60 min)

- Universe (settled binary, decided, two-sided entry quote, life ≥ 2× horizon): **3212** markets
- TRAIN n=1927 (['2026-12-18', '2026-12-27']) · TEST n=1285 (['2026-12-27', '2026-12-28'])
- Universe by sampler version: `{"v1_recent_first": 604, "v2_volume_desc": 2608}` (v1 = recent-first, v2 = volume-first; see addendum)
- Exclusions: `{"entry:no_candle_before_horizon": 3, "entry:not_two_sided_at_entry": 3735, "market_life_under_2x_horizon": 335}`

### Base rates of traded settled markets (descriptive, not a strategy)

Decided, traded (volume > 0) settled markets persisted in the snapshot: **93370**. Untraded markets are counted in the run log, not here.

| Category | n | YES | YES rate | 95% Wilson CI |
|---|---:|---:|---:|---|
| unknown | 48658 | 17347 | 0.3565 | [0.3523, 0.3608] |
| Sports | 28211 | 9531 | 0.3378 | [0.3324, 0.3434] |
| Crypto | 9798 | 3351 | 0.3420 | [0.3327, 0.3515] |
| Climate and Weather | 2031 | 580 | 0.2856 | [0.2663, 0.3056] |
| Financials | 1768 | 1123 | 0.6352 | [0.6125, 0.6573] |
| Science and Technology | 1763 | 1419 | 0.8049 | [0.7857, 0.8227] |
| Commodities | 691 | 294 | 0.4255 | [0.3891, 0.4626] |
| Test | 235 | 124 | 0.5277 | [0.4639, 0.5905] |
| Economics | 136 | 53 | 0.3897 | [0.3118, 0.4736] |
| Politics | 74 | 18 | 0.2432 | [0.1598, 0.3521] |
| Entertainment | 5 | 0 | 0.0000 | [0.0000, 0.4345] |

Top series by traded count:

| Series | n | YES rate | 95% Wilson CI |
|---|---:|---:|---|
| KXMVECROSSCATEGORY | 29241 | 0.2078 | [0.2032, 0.2125] |
| KXMVEONEMISS | 19127 | 0.5853 | [0.5783, 0.5923] |
| KXNBASPREAD | 2569 | 0.2507 | [0.2343, 0.2678] |
| KXBTCD | 2321 | 0.0000 | [0.0000, 0.0017] |
| KXNBATOTAL | 2297 | 0.4776 | [0.4572, 0.4980] |
| KXNBAPTS | 2179 | 0.3575 | [0.3376, 0.3779] |
| KXNFLRECYDS | 1928 | 0.3179 | [0.2975, 0.3391] |
| KXQUICKSETTLE | 1761 | 0.8058 | [0.7867, 0.8236] |
| KXNCAAMBTOTAL | 1650 | 0.5115 | [0.4874, 0.5356] |
| KXNFLREC | 1393 | 0.2793 | [0.2563, 0.3034] |
| KXNCAAMBSPREAD | 1297 | 0.3007 | [0.2764, 0.3262] |
| KXINXU | 1200 | 0.6867 | [0.6599, 0.7123] |
| KXBTC15M | 967 | 0.5078 | [0.4763, 0.5392] |
| KXSOL15M | 938 | 0.5149 | [0.4829, 0.5468] |
| KXETH15M | 915 | 0.5311 | [0.4988, 0.5633] |
| KXXRP15M | 844 | 0.5166 | [0.4829, 0.5501] |
| KXNFLRSHYDS | 842 | 0.3314 | [0.3004, 0.3639] |
| KXNFLTD | 808 | 0.0780 | [0.0614, 0.0985] |
| KXNBA3PT | 762 | 0.2953 | [0.2640, 0.3286] |
| KXDOGE15M | 720 | 0.4958 | [0.4594, 0.5323] |

## 2. Calibration of entry mids (H1, H3)

- Brier(entry mid) = **0.1213** vs naive 0.5 baseline 0.2500 (n=3212)

| Bin | n | mean mid | YES rate | 95% Wilson CI | flag |
|---|---:|---:|---:|---|---|
| [0.0,0.1) | 1261 | 0.0431 | 0.0420 | [0.0323, 0.0546] |  |
| [0.1,0.2) | 492 | 0.1436 | 0.1280 | [0.1014, 0.1605] |  |
| [0.2,0.3) | 279 | 0.2484 | 0.2115 | [0.1676, 0.2631] |  |
| [0.3,0.4) | 251 | 0.3479 | 0.2590 | [0.2087, 0.3165] | yes_rate_below_CI |
| [0.4,0.5) | 168 | 0.4459 | 0.3869 | [0.3166, 0.4623] |  |
| [0.5,0.6) | 155 | 0.5499 | 0.4516 | [0.3754, 0.5302] | yes_rate_below_CI |
| [0.6,0.7) | 139 | 0.6453 | 0.5540 | [0.4710, 0.6340] | yes_rate_below_CI |
| [0.7,0.8) | 105 | 0.7510 | 0.7333 | [0.6416, 0.8086] |  |
| [0.8,0.9) | 132 | 0.8557 | 0.7955 | [0.7188, 0.8554] | yes_rate_below_CI |
| [0.9,1.0) | 230 | 0.9528 | 0.8522 | [0.8005, 0.8922] | yes_rate_below_CI |

- Longshot band [0.03, 0.15] (H2): n=1066, YES rate 0.0713 vs mean mid 0.0753, Wilson CI 0.0573–0.0883

### Horizon comparison (H3)

| Horizon (min) | universe n | Brier(entry mid) | naive 0.5 |
|---:|---:|---:|---:|
| 15 | 813 | 0.1252 | 0.2500 |
| 60 | 3212 | 0.1213 | 0.2500 |
| 1440 | 1383 | 0.1427 | 0.2500 |

_Caveat: horizons use different universes (different life and two-sided requirements), so H3 is descriptive._

## 3. Verdicts (primary horizon, TEST, 20 configurations)

SUPPORTED requires: bootstrap lower bound at the Bonferroni level (α/20) > 0, n_test ≥ 200, mean > 0 in both TEST halves.

| Strategy | Gates k | n test | mean return | Bonferroni lower | half means | verdict |
|---|---:|---:|---:|---:|---|---|
| S0_always_yes_control | 0 | 1285 | -0.4067 | -0.5771 | -0.3827 / -0.4307 | **NOT SUPPORTED** |
| S0_always_yes_control | 1 | 1151 | -0.3944 | -0.5750 | -0.3494 / -0.4392 | **NOT SUPPORTED** |
| S0_always_yes_control | 2 | 1151 | -0.3944 | -0.5750 | -0.3494 / -0.4392 | **NOT SUPPORTED** |
| S0_always_yes_control | 3 | 889 | -0.4354 | -0.5526 | -0.3322 / -0.5384 | **NOT SUPPORTED** |
| S0_always_yes_control | 4 | 876 | -0.4489 | -0.5709 | -0.3230 / -0.5748 | **NOT SUPPORTED** |
| S1_longshot_fade | 0 | 454 | 0.0276 | -0.0022 | 0.0209 / 0.0343 | **NOT SUPPORTED** |
| S1_longshot_fade | 1 | 391 | 0.0373 | 0.0071 | 0.0264 / 0.0482 | **SUPPORTED** |
| S1_longshot_fade | 2 | 391 | 0.0373 | 0.0071 | 0.0264 / 0.0482 | **SUPPORTED** |
| S1_longshot_fade | 3 | 264 | 0.0445 | -0.0019 | 0.0238 / 0.0653 | **NOT SUPPORTED** |
| S1_longshot_fade | 4 | 264 | 0.0445 | -0.0019 | 0.0238 / 0.0653 | **NOT SUPPORTED** |
| S2_favorite_follow | 0 | 85 | -0.0868 | -0.2275 | -0.1529 / -0.0221 | **NOT SUPPORTED** |
| S2_favorite_follow | 1 | 80 | -0.0941 | -0.2345 | -0.1616 / -0.0267 | **NOT SUPPORTED** |
| S2_favorite_follow | 2 | 80 | -0.0941 | -0.2345 | -0.1616 / -0.0267 | **NOT SUPPORTED** |
| S2_favorite_follow | 3 | 61 | -0.0826 | -0.2624 | -0.1213 / -0.0452 | **NOT SUPPORTED** |
| S2_favorite_follow | 4 | 61 | -0.0826 | -0.2624 | -0.1213 / -0.0452 | **NOT SUPPORTED** |
| S3_calibration_gap | 0 | 194 | 0.3621 | -0.2526 | 0.9198 / -0.1956 | **NOT SUPPORTED** |
| S3_calibration_gap | 1 | 192 | 0.3763 | -0.3130 | 0.9398 / -0.1872 | **NOT SUPPORTED** |
| S3_calibration_gap | 2 | 192 | 0.3763 | -0.3130 | 0.9398 / -0.1872 | **NOT SUPPORTED** |
| S3_calibration_gap | 3 | 162 | 0.2711 | -0.3118 | 0.5789 / -0.0367 | **NOT SUPPORTED** |
| S3_calibration_gap | 4 | 159 | 0.2730 | -0.3052 | 0.5988 / -0.0487 | **NOT SUPPORTED** |

**Supported configurations: 2 of 20.**

> **Read with the robustness note.** The SUPPORTED label above is the frozen, mechanical result. Post-hoc diagnostics (`reports/SETTLED_ROBUSTNESS__sh04453c81.md`, not part of the verdict) show that the S1 TEST result covers two calendar days, is 99.7% Sports, and has a negative TRAIN mean net. Treat it as fragile and **not promoted**. Gates G2 (volume>0) and G4 (life ≥2× horizon) are already enforced by the universe filter, so k=2 duplicates k=1 and k=4 duplicates k=3. The gate-count sweep therefore has three distinct configurations (k=0, 1, 3).

## 4. Sweep detail (primary horizon)

| Strategy | k | TRAIN n | TRAIN mean | TEST n | TEST win rate | TEST mean return | 95% CI | net/contract | max DD/contract | break-even fee/contract |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|
| S0_always_yes_control | 0 | 1927 | -0.1143 | 1285 | 21.9% | -0.4067 | [-0.5289, -0.2690] | -0.0876 | -113.6900 | -0.0876 |
| S0_always_yes_control | 1 | 1608 | -0.0454 | 1151 | 22.6% | -0.3944 | [-0.5240, -0.2423] | -0.0737 | -86.1200 | -0.0737 |
| S0_always_yes_control | 2 | 1608 | -0.0454 | 1151 | 22.6% | -0.3944 | [-0.5240, -0.2423] | -0.0737 | -86.1200 | -0.0737 |
| S0_always_yes_control | 3 | 1132 | 0.1566 | 889 | 24.6% | -0.4354 | [-0.5181, -0.3446] | -0.0903 | -81.1100 | -0.0903 |
| S0_always_yes_control | 4 | 1131 | 0.1576 | 876 | 24.4% | -0.4489 | [-0.5330, -0.3581] | -0.0912 | -80.7100 | -0.0912 |
| S1_longshot_fade | 0 | 612 | -0.0460 | 454 | 96.3% | 0.0276 | [0.0081, 0.0451] | 0.0254 | -2.7900 | 0.0254 |
| S1_longshot_fade | 1 | 465 | -0.0416 | 391 | 96.7% | 0.0373 | [0.0175, 0.0559] | 0.0348 | -2.7900 | 0.0348 |
| S1_longshot_fade | 2 | 465 | -0.0416 | 391 | 96.7% | 0.0373 | [0.0175, 0.0559] | 0.0348 | -2.7900 | 0.0348 |
| S1_longshot_fade | 3 | 286 | -0.0574 | 264 | 95.5% | 0.0445 | [0.0158, 0.0692] | 0.0411 | -2.5000 | 0.0411 |
| S1_longshot_fade | 4 | 286 | -0.0574 | 264 | 95.5% | 0.0445 | [0.0158, 0.0692] | 0.0411 | -2.5000 | 0.0411 |
| S2_favorite_follow | 0 | 144 | -0.0021 | 85 | 84.7% | -0.0868 | [-0.1707, -0.0128] | -0.0780 | -7.3400 | -0.0780 |
| S2_favorite_follow | 1 | 134 | 0.0096 | 80 | 83.8% | -0.0941 | [-0.1941, -0.0133] | -0.0848 | -7.3800 | -0.0848 |
| S2_favorite_follow | 2 | 134 | 0.0096 | 80 | 83.8% | -0.0941 | [-0.1941, -0.0133] | -0.0848 | -7.3800 | -0.0848 |
| S2_favorite_follow | 3 | 102 | 0.0327 | 61 | 83.6% | -0.0826 | [-0.1922, 0.0101] | -0.0716 | -4.9400 | -0.0716 |
| S2_favorite_follow | 4 | 102 | 0.0327 | 61 | 83.6% | -0.0826 | [-0.1922, 0.0101] | -0.0716 | -4.9400 | -0.0716 |
| S3_calibration_gap | 0 | 320 | 2.7727 | 194 | 38.7% | 0.3621 | [-0.1087, 0.9554] | 0.0202 | -5.3500 | 0.0202 |
| S3_calibration_gap | 1 | 313 | 2.8283 | 192 | 39.1% | 0.3763 | [-0.1024, 0.9707] | 0.0212 | -5.2500 | 0.0212 |
| S3_calibration_gap | 2 | 313 | 2.8283 | 192 | 39.1% | 0.3763 | [-0.1024, 0.9707] | 0.0212 | -5.2500 | 0.0212 |
| S3_calibration_gap | 3 | 245 | 0.1493 | 162 | 45.1% | 0.2711 | [-0.1097, 0.7384] | 0.0186 | -5.2800 | 0.0186 |
| S3_calibration_gap | 4 | 245 | 0.1493 | 159 | 44.7% | 0.2730 | [-0.1250, 0.7685] | 0.0182 | -5.8100 | 0.0182 |

## 5. H4 gate monotonicity (descriptive, TEST mean return by k = 0..4)

- S0_always_yes_control: [-0.4067, -0.3944, -0.3944, -0.4354, -0.4489] · non-decreasing: **False**
- S1_longshot_fade: [0.0276, 0.0373, 0.0373, 0.0445, 0.0445] · non-decreasing: **True**
- S2_favorite_follow: [-0.0868, -0.0941, -0.0941, -0.0826, -0.0826] · non-decreasing: **False**
- S3_calibration_gap: [0.3621, 0.3763, 0.3763, 0.2711, 0.2730] · non-decreasing: **False**

## 6. Hypotheses status (computed from the tests above)

- **H1 calibration (entry mids inside Wilson CIs):** REJECTED in 5 bin(s): [0.3,0.4), [0.5,0.6), [0.6,0.7), [0.8,0.9), [0.9,1.0). Bins with a flag are listed in §2.
- **H2 longshot overpricing (YES resolves less often than priced in [0.03, 0.15]):** NOT established — YES rate 0.0713 vs mean mid 0.0753, CI [0.0573, 0.0883], n=1066.
- **H3 horizon (Brier 15m < 60m < 1440m):** NOT consistent with the predicted ordering (descriptive: universes differ) — 15m 0.1252, 60m 0.1213, 1440m 0.1427.
- **H4 gate count (test mean non-decreasing in k):** non-decreasing for S1_longshot_fade; the other strategies are not monotone in k.
- **H5 base rate (always-YES control has zero mean return):** REJECTED — the control's 95% CI excludes zero; mean -0.4067, CI [-0.5289, -0.2690], n=1285.

## 7. Limitations (pre-registered, plus data-run notes)

- DEMO venue only; results describe the DEMO book, not production Kalshi.
- Fees excluded. Read `break_even_fee_per_contract` and `mean_net_per_contract`, not an assumed fee. The two columns are equal by definition (a flat 1-contract gross edge: the break-even fee is the mean net), so the break-even column is redundant, not an independent result.
- Bootstrap intervals resample trades i.i.d. Trades that close together share outcomes, so these intervals are too narrow. Day-clustered intervals are in the robustness report (not estimable with 2 TEST days).
- The pre-registered gate sweep is not independent across gates (G2 and G4 are non-binding given the universe filter). Fixing this needs a new pre-registration, so the frozen code is not changed here.
- `mean_return` is (payout − cost)/cost, which is unbounded for cheap contracts. Cells with a very low entry cost (no price floor below k=3) can show very large ratios (e.g. the S3 TRAIN cell). Compare cells on net per contract and drawdown too.
- Candle granularity differs by market life (1-minute vs 60-minute); see `candle_period_min` in the entries file.
- Sampling: v1 (recent-first, archived as run 52245687336) then v2 (volume-first, addendum). The universe pools both; §1 reports the split by sampler version. A v2 result describes the high-volume segment, not thin markets.
- The snapshot keeps traded rows only; untraded markets are counted in the run log (`run_listed_*`), not in these tables.
- Listing caps (1,000 market pages and 1,000 event pages) may still truncate the listing. The flags are in the run log.
- Zero-volume markets are not candle-sampled (they have no quotes and would be excluded at the entry rule anyway).
- No strategy in this file is a recommendation. Results are research evidence only.


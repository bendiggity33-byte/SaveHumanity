# Price-tick coverage by market category (e2f2e383)

Generated 2026-12-28T00:31:06Z from `data/savehumanity.db` (read-only). Total price ticks: **72,931** across **538** series.

Classification uses series-name prefix rules in `scripts/category_coverage_report.py`. `Unclassified` series are listed below so rules can be extended with evidence.

| Category | Series | Price ticks | Share |
|---|---:|---:|---:|
| Sports | 169 | 39,548 | 54.2% |
| Combo (multivariate) | 3 | 13,713 | 18.8% |
| Unclassified | 300 | 11,063 | 15.2% |
| Crypto | 3 | 4,287 | 5.9% |
| Weather | 59 | 2,610 | 3.6% |
| Mentions/culture | 2 | 1,704 | 2.3% |
| Economics/finance | 2 | 6 | 0.0% |

## Top 15 series by ticks (per category)

**Sports**

| Series | Ticks |
|---|---:|
| `KXNFLPASSYDSPRECISE` | 13,965 |
| `KXESOCCERGAME` | 1,839 |
| `KXNFLRSHYDSPRECISE` | 1,496 |
| `KXNFLRECYDSPRECISE` | 1,260 |
| `KXEPLSCORE` | 776 |
| `KXNCAAMBGAME` | 658 |
| `KXNHLAST` | 611 |
| `KXNHLGOAL` | 568 |
| `KXNHLPTS` | 539 |
| `KXEFLL2TOTAL` | 504 |
| `KXNCAAWBGAME` | 492 |
| `KXENGNLTOTAL` | 492 |
| `KXNBA3PT` | 404 |
| `KXNBA3PTPROT` | 392 |
| `KXNBAASTPROT` | 351 |

**Combo (multivariate)**

| Series | Ticks |
|---|---:|
| `KXMVECROSSCATEGORY` | 7,728 |
| `KXMVEONEMISS` | 5,852 |
| `KXMVECROSSCATEGORY0` | 133 |

**Unclassified**

| Series | Ticks |
|---|---:|
| `KXDOTA2MAP` | 296 |
| `KXEBASKETBALLGAME` | 276 |
| `KXBELGIANPLTOTAL` | 252 |
| `KXAFCCLSCORE` | 210 |
| `KXCS2MAP` | 200 |
| `KXTXERCOTPEAKD` | 190 |
| `KXBELGIANPLSPREAD` | 170 |
| `KXDOTA2GAME` | 146 |
| `KXTHAIL1TOTAL` | 144 |
| `KXSCOTTISHPREM1HTOTAL` | 140 |
| `KXSERIEBTOTAL` | 138 |
| `KXSCOCHAMPTOTAL` | 126 |
| `KXHORMUZWEEKLY` | 126 |
| `KXDIESELD` | 126 |
| `KXTSAD` | 120 |

**Crypto**

| Series | Ticks |
|---|---:|
| `KXXRP` | 1,482 |
| `KXCRYPTOLEAD15M` | 1,455 |
| `KXXRPD` | 1,350 |

**Weather**

| Series | Ticks |
|---|---:|
| `KXRAINPHILM` | 63 |
| `KXRAINSFOM` | 48 |
| `KXLOWCVHHH` | 48 |
| `KXLOWCSBGR` | 48 |
| `KXLOWCRKSI` | 48 |
| `KXLOWCRJTT` | 48 |
| `KXLOWCLTFM` | 48 |
| `KXLOWCLSGG` | 48 |
| `KXLOWCEHAM` | 48 |
| `KXLOWCEGLL` | 48 |
| `KXLOWCEDDB` | 48 |
| `KXLOWCEBBR` | 48 |
| `KXHIGHCVHHH` | 48 |
| `KXHIGHCSBGR` | 48 |
| `KXHIGHCRKSI` | 48 |

**Mentions/culture**

| Series | Ticks |
|---|---:|
| `KXYTVIEWSHIGH` | 1,599 |
| `KXYTVIEWSW` | 105 |

**Economics/finance**

| Series | Ticks |
|---|---:|
| `KXWTITHRESHOLD` | 3 |
| `KXGOLDTHRESHOLD` | 3 |

## Caveats

- Ticks are snapshots of the demo order book, not executed trades.
- Combo (MVE) series are multivariate parlays; treated separately.
- Sports tickers are present in the data, but Kalshi DEMO sports trading is geo-restricted from the Actions runner (issue #110), so no sports orders can be placed from this runner.

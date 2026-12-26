# PRICE × TIME RESEARCH (futures/forex/contracts/perps-style series)

_Generated 2026-12-25 23:48:41Z UTC. Source labels in DB: ['SEED_SYNTHETIC']._

> **DATA PROVENANCE: SYNTHETIC SEED** — fictional teams/players/prices. Projections only; never bettable.

## Move-feed integrity audit (why this section was rebuilt 2026-12-25)
Logged moves: 240. Classified genuine (established live baseline): 14. First-quote/empty-book artifacts: 226 (94.2%).
| Class | Moves |
|---|---|
| OPEN_BOOK_ARTIFACT | 219 |
| REAL_MOVE | 14 |
| WARMUP | 6 |
| YOUNG_SERIES | 1 |

Root cause: the detector compared the newest tick to the previous observable tick, with a fallback to the oldest tick in the series. For a just-listed market the first tick has an empty book (no bid, no ask → mid $0.00); minutes later the book fills and the series 'jumps' to ~$0.50. 219 of 240 historical rows started from exactly $0.00 and 174 landed on exactly $0.505 — those are listing artifacts, not news events.
Fix (this session, `price_tracker.detect_moves`): a move is now only logged when the baseline is an established live quote — reference tick at least 600s old, reference price above the zero-book epsilon, and not the first observation of a ≤3-tick series. Suppressed scans are counted in `price_move_scan` in the run summary instead of being written to the feed. Historical rows are kept (audit trail) and shown below with their class.

### Artifact clusters (retained as audit trail, excluded from event counts)
Grouped by series + from/to price + class, so a thousand identical listing artifacts read as one line instead of a thousand.
| Series | From $ | To $ | Class | Moves |
|---|---|---|---|---|
| KXESOCCERGAME | 0.0 | 0.505 | OPEN_BOOK_ARTIFACT | 84 |
| KXEBASKETBALLGAME | 0.0 | 0.505 | OPEN_BOOK_ARTIFACT | 16 |
| KXITFWSETWINNER | 0.0 | 0.505 | OPEN_BOOK_ARTIFACT | 8 |
| KXNCAAF1QSPREAD | 0.0 | 0.505 | OPEN_BOOK_ARTIFACT | 8 |
| KXNBAPTSPROT | 0.0 | 0.505 | OPEN_BOOK_ARTIFACT | 7 |
| KXNFLTDPROT | 0.0 | 0.505 | OPEN_BOOK_ARTIFACT | 7 |
| KXNFLTD | 0.0 | 0.505 | OPEN_BOOK_ARTIFACT | 6 |
| KXNFLRECYDS | 0.0 | 0.505 | OPEN_BOOK_ARTIFACT | 5 |
| KXNFLTEAMFIRSTTD | 0.0 | 0.505 | OPEN_BOOK_ARTIFACT | 5 |
| KXNBAPTS | 0.0 | 0.5 | OPEN_BOOK_ARTIFACT | 4 |
| KXNBAPTS | 0.0 | 0.505 | OPEN_BOOK_ARTIFACT | 4 |
| KXNBAREBPROT | 0.0 | 0.505 | OPEN_BOOK_ARTIFACT | 4 |
| KXNFLFIRSTTD | 0.0 | 0.505 | OPEN_BOOK_ARTIFACT | 4 |
| KXNCAAF1Q | 0.0 | 0.505 | OPEN_BOOK_ARTIFACT | 3 |
| KXNBAPTS | 0.0 | 0.495 | OPEN_BOOK_ARTIFACT | 3 |
| KXNBABLK | 0.0 | 0.5 | OPEN_BOOK_ARTIFACT | 2 |
| KXNBAREB | 0.0 | 0.5 | OPEN_BOOK_ARTIFACT | 2 |
| KXNFL1HTD | 0.0 | 0.505 | OPEN_BOOK_ARTIFACT | 2 |
| KXNFLREC | 0.0 | 0.505 | OPEN_BOOK_ARTIFACT | 2 |
| KXNBAREB | 0.0 | 0.505 | OPEN_BOOK_ARTIFACT | 2 |
| KXNFLREC | 0.0 | 0.65 | OPEN_BOOK_ARTIFACT | 2 |
| KXNBAAST | 0.065 | 0.5 | WARMUP | 1 |
| KXNBAAST | 0.505 | 0.035 | WARMUP | 1 |
| KXNBAPRA | 0.705 | 0.5 | WARMUP | 1 |
| KXNBAPRA | 0.71 | 0.5 | WARMUP | 1 |
| KXNBAPTS | 0.26 | 0.135 | WARMUP | 1 |
| KXNBAREB | 0.5 | 0.695 | WARMUP | 1 |
| KXDEMOFUTHOURLY | 0.835 | 0.725 | YOUNG_SERIES | 1 |
| KXESOCCERGAME | 0.0 | 0.575 | OPEN_BOOK_ARTIFACT | 1 |
| KXESOCCERGAME | 0.0 | 0.53 | OPEN_BOOK_ARTIFACT | 1 |
| KXNBA2D | 0.0 | 0.505 | OPEN_BOOK_ARTIFACT | 1 |
| KXNBA2DPROT | 0.0 | 0.505 | OPEN_BOOK_ARTIFACT | 1 |
| KXNBA3PT | 0.0 | 0.48 | OPEN_BOOK_ARTIFACT | 1 |
| KXNBA3PT | 0.0 | 0.16 | OPEN_BOOK_ARTIFACT | 1 |
| KXNBA3PTPROT | 0.0 | 0.505 | OPEN_BOOK_ARTIFACT | 1 |
| KXNBABLK | 0.0 | 0.67 | OPEN_BOOK_ARTIFACT | 1 |
| KXNBABLKPROT | 0.0 | 0.5 | OPEN_BOOK_ARTIFACT | 1 |
| KXNBAPTS | 0.0 | 0.24 | OPEN_BOOK_ARTIFACT | 1 |
| KXNBAPTSDAYLEADER | 0.0 | 0.505 | OPEN_BOOK_ARTIFACT | 1 |
| KXNBASTOCK | 0.0 | 0.5 | OPEN_BOOK_ARTIFACT | 1 |
| KXNBATOTAL | 0.0 | 0.985 | OPEN_BOOK_ARTIFACT | 1 |
| KXNFLREC | 0.0 | 0.485 | OPEN_BOOK_ARTIFACT | 1 |
| KXNFLREC | 0.0 | 0.58 | OPEN_BOOK_ARTIFACT | 1 |
| KXNFLREC | 0.0 | 0.635 | OPEN_BOOK_ARTIFACT | 1 |
| KXNFLREC | 0.0 | 0.49 | OPEN_BOOK_ARTIFACT | 1 |
| KXNFLREC | 0.0 | 0.645 | OPEN_BOOK_ARTIFACT | 1 |
| KXNFLRECYDS | 0.0 | 0.385 | OPEN_BOOK_ARTIFACT | 1 |
| KXNFLRECYDS | 0.0 | 0.565 | OPEN_BOOK_ARTIFACT | 1 |
| KXNFLRRYDS | 0.0 | 0.865 | OPEN_BOOK_ARTIFACT | 1 |
| KXNFLRRYDS | 0.0 | 0.75 | OPEN_BOOK_ARTIFACT | 1 |
| KXNFLRRYDS | 0.0 | 0.505 | OPEN_BOOK_ARTIFACT | 1 |
| KXNFLRSHYDS | 0.0 | 0.46 | OPEN_BOOK_ARTIFACT | 1 |
| KXNFLRSHYDS | 0.0 | 0.485 | OPEN_BOOK_ARTIFACT | 1 |
| KXTRUMPACTD | 0.0 | 0.505 | OPEN_BOOK_ARTIFACT | 1 |
| KXESOCCERGAME | 0.0 | 0.5 | OPEN_BOOK_ARTIFACT | 1 |
| KXNBA3PT | 0.0 | 0.505 | OPEN_BOOK_ARTIFACT | 1 |
| KXNBA3PT | 0.0 | 0.155 | OPEN_BOOK_ARTIFACT | 1 |
| KXNBAPTS | 0.0 | 0.235 | OPEN_BOOK_ARTIFACT | 1 |
| KXNBATOTAL | 0.0 | 0.98 | OPEN_BOOK_ARTIFACT | 1 |
| KXNFLREC | 0.0 | 0.465 | OPEN_BOOK_ARTIFACT | 1 |
| KXNFLREC | 0.0 | 0.495 | OPEN_BOOK_ARTIFACT | 1 |
| KXNFLRECYDS | 0.0 | 0.42 | OPEN_BOOK_ARTIFACT | 1 |
| KXNFLRECYDS | 0.0 | 0.58 | OPEN_BOOK_ARTIFACT | 1 |
| KXNFLRRYDS | 0.0 | 0.835 | OPEN_BOOK_ARTIFACT | 1 |
| KXNFLRRYDS | 0.0 | 0.78 | OPEN_BOOK_ARTIFACT | 1 |
| KXNFLRSHYDS | 0.0 | 0.435 | OPEN_BOOK_ARTIFACT | 1 |
| KXNFLRSHYDS | 0.0 | 0.52 | OPEN_BOOK_ARTIFACT | 1 |

### Genuine >= $0.10 moves with news attribution
| ID | Ticker | From $ | To $ | Move $ | News status |
|---|---|---|---|---|---|
| 120 | KXNBA3PT-26DEC25PHILAL-LALSMAMUKELASHVILI54-1 | 0.46 | 0.32 | -0.14 | NO_NEWS_FOUND |
| 121 | KXNBA3PT-26DEC25PHILAL-LALSMAMUKELASHVILI54-2 | 0.5 | 0.07 | -0.43 | NO_NEWS_FOUND |
| 127 | KXNBAPRA-26DEC25PHILAL-PHIABONA30-10 | 0.26 | 0.45 | 0.19 | NO_NEWS_FOUND |
| 128 | KXNBAPRA-26DEC25PHILAL-PHIABONA30-15 | 0.06 | 0.225 | 0.165 | NO_NEWS_FOUND |
| 175 | KXNFLRECYDS-26DEC25BUFDEN-BUFDKNOX88-5 | 0.23 | 0.345 | 0.115 | NO_NEWS_FOUND |
| 177 | KXNFLRECYDS-26DEC25BUFDEN-BUFKCOLEMAN0-5 | 0.34 | 0.575 | 0.235 | NO_NEWS_FOUND |
| 183 | KXNFLRECYDS-26DEC25BUFDEN-DENRHARVEY12-75 | 0.495 | 0.195 | -0.3 | NO_NEWS_FOUND |
| 188 | KXNFLRSHYDS-26DEC25BUFDEN-BUFRDAVIS7-5 | 0.18 | 0.345 | 0.165 | NO_NEWS_FOUND |
| 189 | KXNFLRSHYDS-26DEC25BUFDEN-BUFTJOHNSON26-5 | 0.17 | 0.27 | 0.1 | NO_NEWS_FOUND |
| 214 | KXNBA3PT-26DEC25DENGSW-DENDJONES5-5 | 0.035 | 0.5 | 0.465 | NO_NEWS_FOUND |
| 217 | KXNBA3PT-26DEC25PHILAL-LALSMAMUKELASHVILI54-1 | 0.46 | 0.315 | -0.145 | NO_NEWS_FOUND |
| 218 | KXNBA3PT-26DEC25PHILAL-LALSMAMUKELASHVILI54-2 | 0.5 | 0.075 | -0.425 | NO_NEWS_FOUND |
| 219 | KXNBAPRA-26DEC25PHILAL-PHIABONA30-10 | 0.26 | 0.46 | 0.2 | NO_NEWS_FOUND |
| 236 | KXNFLRECYDS-26DEC25BUFDEN-DENRHARVEY12-75 | 0.495 | 0.185 | -0.31 | NO_NEWS_FOUND |

### Tick-store book-quality audit (the deeper root cause)
| Metric | Ticks | Share |
|---|---|---|
| Total ticks stored | 40087 | 100.0% |
| Live two-sided book (0 < bid <= ask < 1) | 626 | 1.6% |
| Empty book reported as bid 0 / ask 0 | 25203 | 62.9% |
| Empty book reported as bid 0 / ask 100 | 12490 | 31.2% |
| Stored with no mid (post-fix behaviour) | 0 | 0.0% |

39461 of 40087 ticks (98.4%) came from a book with no real quote. Averaging an empty book produced $0.00 and $0.50 prices that never traded. Two changes land with this report: (1) `record_tick` now stores a mid only when 0 < bid <= ask < 1, and (2) the collector ticks only markets with a live book, counting the rest as a liquidity statistic instead of writing them as prices. Historical ticks are preserved; every analysis below ignores dead-book rows.

## Time-to-close volatility (the price-vs-time question)
Per-hour absolute mid-price movement, bucketed by hours remaining before contract close. Empty-book ticks (mid exactly $0.00, i.e. no bid and no ask) are counted, never averaged in as prices.
| Bucket | Hours to close (lo–hi) | Obs | Mean |Δmid|/h | Median |Δmid|/h | Mean tick gap (h) |
|---|---|---|---|---|---|
| 1 | -2.1–26.0 | 99 | 0.0078 | 0.0 | 0.35 |
| 2 | 43.7–46.2 | 99 | 0.0904 | 0.0 | 0.35 |
| 3 | 46.2–50.1 | 99 | 0.0904 | 0.0 | 0.41 |
| 4 | 51.2–74.4 | 99 | 0.001 | 0.0 | 0.39 |
| 5 | 74.4–337.1 | 102 | 0.0 | 0.0 | 0.37 |

Ticks examined: 40087; of those with a zero-empty book: 39461. A monotone rise in |Δmid|/h as hours-to-close fall supports the convergence hypothesis; flat or falling volatility near expiry supports the opposite (prices already resolved, or illiquid noise). One collect sample is not enough to conclude — the table is regenerated every run so the slope becomes testable.

## Per-contract time-price summaries (sample)
| Ticker | Ticks | First $ | Last $ | Range $ |
|---|---|---|---|---|
| KXAAAGASCDAK-26DEC26-LD | 4 | 0.5 | 0.5 | 0.0 |
| KXAAAGASCDAK-26DEC26-LI | 4 | 0.5 | 0.5 | 0.0 |
| KXAAAGASCDAK-26DEC26-MC | 4 | 0.5 | 0.5 | 0.0 |
| KXAAAGASCDAK-26DEC26-SD | 4 | 0.5 | 0.5 | 0.0 |
| KXAAAGASCDAK-26DEC26-SI | 4 | 0.5 | 0.5 | 0.0 |
| KXAAAGASCDAL-26DEC26-LD | 4 | 0.5 | 0.5 | 0.0 |
| KXAAAGASCDAL-26DEC26-LI | 4 | 0.5 | 0.5 | 0.0 |
| KXAAAGASCDAL-26DEC26-MC | 4 | 0.5 | 0.5 | 0.0 |
| KXAAAGASCDAL-26DEC26-SD | 4 | 0.5 | 0.5 | 0.0 |
| KXAAAGASCDAL-26DEC26-SI | 4 | 0.5 | 0.5 | 0.0 |
| KXAAAGASCDAR-26DEC26-LD | 4 | 0.5 | 0.5 | 0.0 |
| KXAAAGASCDAR-26DEC26-LI | 4 | 0.5 | 0.5 | 0.0 |
| KXAAAGASCDAR-26DEC26-MC | 4 | 0.5 | 0.5 | 0.0 |
| KXAAAGASCDAR-26DEC26-SD | 4 | 0.5 | 0.5 | 0.0 |
| KXAAAGASCDAR-26DEC26-SI | 4 | 0.5 | 0.5 | 0.0 |
| KXAAAGASCDAZ-26DEC26-LD | 4 | 0.5 | 0.5 | 0.0 |
| KXAAAGASCDAZ-26DEC26-LI | 4 | 0.5 | 0.5 | 0.0 |
| KXAAAGASCDAZ-26DEC26-MC | 4 | 0.5 | 0.5 | 0.0 |
| KXAAAGASCDAZ-26DEC26-SD | 4 | 0.5 | 0.5 | 0.0 |
| KXAAAGASCDAZ-26DEC26-SI | 4 | 0.5 | 0.5 | 0.0 |
| KXAAAGASCDCA-26DEC26-LD | 4 | 0.0 | 0.0 | 0.0 |
| KXAAAGASCDCA-26DEC26-LI | 4 | 0.0 | 0.0 | 0.0 |
| KXAAAGASCDCA-26DEC26-MC | 4 | 0.0 | 0.0 | 0.0 |
| KXAAAGASCDCA-26DEC26-SD | 4 | 0.5 | 0.5 | 0.0 |
| KXAAAGASCDCA-26DEC26-SI | 4 | 0.5 | 0.5 | 0.0 |
| KXAAAGASCDCO-26DEC26-LD | 4 | 0.0 | 0.0 | 0.0 |
| KXAAAGASCDCO-26DEC26-LI | 4 | 0.0 | 0.0 | 0.0 |
| KXAAAGASCDCO-26DEC26-MC | 4 | 0.0 | 0.0 | 0.0 |
| KXAAAGASCDCO-26DEC26-SD | 4 | 0.0 | 0.0 | 0.0 |
| KXAAAGASCDCO-26DEC26-SI | 4 | 0.0 | 0.0 | 0.0 |
| KXAAAGASCDCT-26DEC26-LD | 4 | 0.0 | 0.0 | 0.0 |
| KXAAAGASCDCT-26DEC26-LI | 4 | 0.0 | 0.0 | 0.0 |
| KXAAAGASCDCT-26DEC26-MC | 4 | 0.475 | 0.475 | 0.0 |
| KXAAAGASCDCT-26DEC26-SD | 4 | 0.0 | 0.0 | 0.0 |
| KXAAAGASCDCT-26DEC26-SI | 4 | 0.0 | 0.0 | 0.0 |
| KXAAAGASCDDE-26DEC26-LD | 4 | 0.0 | 0.0 | 0.0 |
| KXAAAGASCDDE-26DEC26-LI | 4 | 0.0 | 0.0 | 0.0 |
| KXAAAGASCDDE-26DEC26-MC | 4 | 0.0 | 0.0 | 0.0 |
| KXAAAGASCDDE-26DEC26-SD | 4 | 0.0 | 0.0 | 0.0 |
| KXAAAGASCDDE-26DEC26-SI | 4 | 0.0 | 0.0 | 0.0 |

## Hypotheses under test (with the exact statistic used)
| # | Hypothesis | Statistic | Current status |
|---|---|---|---|
| 1 | Price converges to fundamental probability as seconds_to_close → 0 | Bucketed |Δmid|/h by hours-to-close (table above); plus price-vs-model gap by decile | Instrumented; needs multi-tick live series |
| 2 | Sharp moves cluster around scheduled news/revisions | Share of genuine moves within ±15 min of a forecast/injury revision timestamp | Blocked on genuine moves (feed was artifact-dominated until this fix) |
| 3 | Overnight and weekend hours are illiquid and drift | Mean |Δmid|/h grouped by UTC hour of the baseline tick | Not yet computed — needs >= 24h of ticks |
| 4 | Longshot contracts (< 0.10) are systematically overpriced | Calibration: realized resolution rate vs entry price bucket, per category | Needs settlements (n = 0 today) |
| 5 | Favourite-longshot bias is stronger on same-day markets than long-dated futures | Same as (4), split by hours-to-close at entry | Needs settlements |

Every row above is computable from tables already in the DB — no new collection pipeline is required to start answering them.

# Official NBA Injury PDF Audit & Consecutive-Report Transitions (sh5d9766f0)

- **Session:** `arena/5d9766f0-savehumanity` | **Generated:** `2026-12-26T21:57:04.039949+00:00`
- **Latest Official Report Revision:** **2026-12-26 04:00 PM ET** (`2026-12-26T21:00:00Z`)
- **Retrieved At (UTC):** `2026-12-26T21:25:00Z`
- **Official Source PDF:** [https://ak-static.cms.nba.com/referee/injury/Injury-Report_2026-12-26_04_00PM.pdf](https://ak-static.cms.nba.com/referee/injury/Injury-Report_2026-12-26_04_00PM.pdf)
- **Related Defect Issue:** [#134](https://github.com/bendiggity33-byte/SaveHumanity/issues/134)

## 1. Critical Verified Defect in Archived Repo Injury Files

| Metric | Value |
|---|---|
| Archived `.pdf` files inspected | **42** |
| Real `%PDF-` magic-byte headers | **0** |
| Next.js HTML pages disguised as `.pdf` | **42** |
| File size range | 205,097 – 250,443 bytes |
| Unique real `ak-static.cms.nba.com` PDF URLs recovered from `__NEXT_DATA__` | **162** |
| ESPN injury JSON snapshots checked (`data/injuries/*/*.json`) | **200** |
| ESPN injury JSON snapshots with non-zero rows | **0** |

### Recovered Official PDF URL Ranges by Date

| Date Label | Unique PDFs | First Report | Latest Report |
|---|---|---|---|
| December 25 | 95 | `Injury-Report_2026-12-25_01_00AM.pdf` | `Injury-Report_2026-12-25_12_45PM.pdf` |
| December 26 | 67 | `Injury-Report_2026-12-26_01_00AM.pdf` | `Injury-Report_2026-12-26_12_45PM.pdf` |

### ESPN Injury JSON Snapshot Audit (Empty-Row Defect)

| League | Snapshots | Non-Zero Rows | Unique SHA-256 | Earliest Rev UTC | Latest Rev UTC |
|---|---|---|---|---|---|
| nba | 40 | 0 | 1 | `2026-12-25T22:05:25Z` | `2026-12-26T21:14:38Z` |
| ncaaf | 40 | 0 | 1 | `2026-12-25T22:05:22Z` | `2026-12-26T21:14:29Z` |
| ncaam | 40 | 0 | 1 | `2026-12-25T22:05:22Z` | `2026-12-26T21:14:38Z` |
| ncaaw | 40 | 0 | 1 | `2026-12-25T22:05:29Z` | `2026-12-26T21:14:32Z` |
| nfl | 40 | 0 | 1 | `2026-12-25T22:05:26Z` | `2026-12-26T21:14:32Z` |

## 2. Official 2026-12-26 NBA Injury Report Snapshots (Verified Live)

| Label | Revision UTC | Player Rows | Teams Not Yet Submitted | Official PDF |
|---|---|---|---|---|
| 09:00 AM ET | `2026-12-26T14:00:00Z` | 84 | 22 | [PDF](https://ak-static.cms.nba.com/referee/injury/Injury-Report_2026-12-26_09_00AM.pdf) |
| 12:45 PM ET | `2026-12-26T17:45:00Z` | 85 | 22 | [PDF](https://ak-static.cms.nba.com/referee/injury/Injury-Report_2026-12-26_12_45PM.pdf) |
| 04:00 PM ET | `2026-12-26T21:00:00Z` | 93 | 21 | [PDF](https://ak-static.cms.nba.com/referee/injury/Injury-Report_2026-12-26_04_00PM.pdf) |

## 3. Net Status Transitions: 09:00 AM ET → 04:00 PM ET (22 changes)

| Matchup | Team | Player | From → To | Direction | Severity | Reason |
|---|---|---|---|---|---|---|
| CHA@ATL | ATL | **Castro, Rafael** | Questionable → Out | DOWNGRADED | LOW_TWO_WAY | G League - Two-Way |
| CHA@ATL | CHA | **Allen, Grayson** | Questionable → Out | DOWNGRADED | HIGH_RULED_OUT | Injury/Illness - Right Knee Inflammation |
| DET@CHI | CHI | **Essengue, Noa** | Questionable → Probable | UPGRADED | LOW_INCREMENTAL | Injury/Illness - Left Hip Contusion |
| DET@CHI | CHI | **Williams, Patrick** | Questionable → Out | DOWNGRADED | HIGH_RULED_OUT | Injury/Illness - Right Hamstring Tightness / Soreness |
| DET@CHI | CHI | **Wilson, Caleb** | Questionable → Probable | UPGRADED | LOW_INCREMENTAL | Injury/Illness - Right Metacarpal Fracture |
| DET@CHI | DET | **Harkless, Elijah** | NOT_LISTED → Out | ADDED | LOW_TWO_WAY | G League - Two-Way |
| IND@UTA | IND | **Brown, Kobe** | NOT_LISTED → Out | ADDED | LOW_TWO_WAY | G League - Two-Way |
| IND@UTA | IND | **Smith, Braden** | NOT_LISTED → Out | ADDED | LOW_TWO_WAY | G League - Two-Way |
| NOP@BKN | NOP | **Mathurin, Bennedict** | Questionable → Available | UPGRADED | HIGH_CLEARED | Injury/Illness - Left Plantar Fasciitis |
| NOP@BKN | NOP | **Matkovic, Karlo** | Questionable → Available | UPGRADED | HIGH_CLEARED | Injury/Illness - Left Achilles Tendinitis |
| PHX@DAL | DAL | **Biberovic, Tarik** | Questionable → Probable | UPGRADED | LOW_INCREMENTAL | Injury/Illness - Right Heel Bursitis |
| PHX@DAL | DAL | **Lawal, Tobi** | Questionable → Doubtful | DOWNGRADED | LOW_INCREMENTAL | Injury/Illness - Right Ankle Impingement |
| PHX@DAL | DAL | **Marshall, Naji** | Questionable → Probable | UPGRADED | LOW_INCREMENTAL | Injury/Illness - Right Shoulder Stinger |
| POR@WAS | WAS | **Ayton, Deandre** | NOT_LISTED → Available | ADDED | LOW_INCREMENTAL | Injury/Illness - Illness |
| POR@WAS | WAS | **Davis, Anthony** | Questionable → Out | DOWNGRADED | HIGH_RULED_OUT | Injury/Illness - Mid back soreness |
| POR@WAS | WAS | **George, Kyshawn** | Questionable → Out | DOWNGRADED | HIGH_RULED_OUT | Injury/Illness - Right Groin Soreness |
| TOR@ORL | ORL | **Richardson, Jase** | Questionable → Out | DOWNGRADED | HIGH_RULED_OUT | Injury/Illness - Concussion Protocol |
| WAS@CLE | CLE | **Austin, Zack** | NOT_LISTED → Out | ADDED | LOW_TWO_WAY | G League - Two-Way |
| WAS@CLE | CLE | **Omier, Norchad** | NOT_LISTED → Out | ADDED | LOW_TWO_WAY | G League - Two-Way |
| WAS@CLE | CLE | **Tomlin, Nae'Qwan** | NOT_LISTED → Out | ADDED | LOW_INCREMENTAL | Injury/Illness - Low Back Stress Reaction |
| WAS@CLE | CLE | **Tyson, Jaylon** | NOT_LISTED → Out | ADDED | LOW_INCREMENTAL | Injury/Illness - Right Ankle Injury Management |
| WAS@CLE | CLE | **Udeh Jr., Ernest** | NOT_LISTED → Out | ADDED | LOW_TWO_WAY | G League - Two-Way |

## 4. Kalshi Live Two-Sided Price Cross-Reference (±2h Around Revision)

- Non-G-League transitions checked: **13**
- Matched with BOTH pre- and post-revision live two-sided ticks: **0**

| Matchup | Player | Transition | Kalshi Ticker | Pre Mid | Post Mid | Δmid | Coverage Note |
|---|---|---|---|---|---|---|---|
| DET@CHI | Essengue, Noa | Questionable→Probable | `KXNBAGAME-26DEC26DETCHI-CHI` | None | None | None | ticks_exist_outside_window (1798247721..1798283044) |
| DET@CHI | Williams, Patrick | Questionable→Out | `KXNBAGAME-26DEC26DETCHI-CHI` | None | None | None | ticks_exist_outside_window (1798247721..1798283044) |
| DET@CHI | Wilson, Caleb | Questionable→Probable | `KXNBAGAME-26DEC26DETCHI-CHI` | None | None | None | ticks_exist_outside_window (1798247721..1798283044) |
| NOP@BKN | Mathurin, Bennedict | Questionable→Available | `KXNBAGAME-26DEC26NOPBKN-NOP` | None | None | None | ticks_exist_outside_window (1798247721..1798270345) |
| NOP@BKN | Matkovic, Karlo | Questionable→Available | `KXNBAGAME-26DEC26NOPBKN-NOP` | None | None | None | ticks_exist_outside_window (1798247721..1798270345) |
| PHX@DAL | Biberovic, Tarik | Questionable→Probable | `KXNBAGAME-26DEC26PHXDAL-DAL` | None | None | None | ticks_exist_outside_window (1798247721..1798276289) |
| PHX@DAL | Lawal, Tobi | Questionable→Doubtful | `KXNBAGAME-26DEC26PHXDAL-DAL` | None | None | None | ticks_exist_outside_window (1798247721..1798276289) |
| PHX@DAL | Marshall, Naji | Questionable→Probable | `KXNBAGAME-26DEC26PHXDAL-DAL` | None | None | None | ticks_exist_outside_window (1798247721..1798276289) |
| POR@WAS | Ayton, Deandre | NOT_LISTED→Available | `KXNBAGAME-26DEC26PORWAS-WAS` | None | None | None | ticks_exist_outside_window (1798247721..1798271338) |
| POR@WAS | Davis, Anthony | Questionable→Out | `KXNBAGAME-26DEC26PORWAS-WAS` | None | None | None | ticks_exist_outside_window (1798247721..1798271338) |
| POR@WAS | George, Kyshawn | Questionable→Out | `KXNBAGAME-26DEC26PORWAS-WAS` | None | None | None | ticks_exist_outside_window (1798247721..1798271338) |
| TOR@ORL | Richardson, Jase | Questionable→Out | `KXNBAGAME-26DEC26TORORL-ORL` | None | None | None | ticks_exist_outside_window (1798247721..1798273621) |
| CHA@ATL | Allen, Grayson | Questionable→Out | `KXNBAGAME-26DEC26CHAATL-CHA` | None | None | None | ticks_exist_outside_window (1798247721..1798283044) |

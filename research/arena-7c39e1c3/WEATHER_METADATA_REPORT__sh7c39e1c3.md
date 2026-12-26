# Weather Market Metadata Evidence Pack

**Session:** `arena/7c39e1c3-savehumanity`  
**Generated:** `2026-12-26T21:28:56.949403Z`  
**Scope:** read-only ticker/city/NWS-station metadata research; no orders or settlement claims.

## Summary

| Metric | Value |
|---|---:|
| Weather market rows in stored snapshot | 437 |
| Weather series | 61 |
| Metadata groups (series × city × metric × period) | 96 |
| Distinct parsed cities | 51 |
| Groups with a verified research alias | 16 |
| Groups without a verified station | 80 |
| Ambiguous groups | 0 |
| Unsupported-title groups | 0 |
| Unsupported market rows | 0 |
| Series spanning multiple cities | 1 |

## Series-to-city mapping

`VERIFIED_NWS_STATION_RESEARCH_ALIAS` means only that an explicit alias and an official NWS station record were verified. It does **not** prove the contract settlement station.

| Series | City | Metric | Period | Rows | Mapping | Station | Official source |
|---|---|---|---|---:|---|---|---|
| KXHIGHCEBBR | Brussels | maximum_temperature | Dec 26, 2026 | 6 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXHIGHCEDDB | Berlin | maximum_temperature | Dec 26, 2026 | 6 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXHIGHCEGLL | London | maximum_temperature | Dec 26, 2026 | 6 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXHIGHCEHAM | Amsterdam | maximum_temperature | Dec 26, 2026 | 6 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXHIGHCLSGG | Geneva | maximum_temperature | Dec 26, 2026 | 6 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXHIGHCLTFM | Istanbul | maximum_temperature | Dec 26, 2026 | 6 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXHIGHCRJTT | Tokyo | maximum_temperature | Dec 26, 2026 | 6 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXHIGHCRKSI | Seoul | maximum_temperature | Dec 26, 2026 | 6 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXHIGHCSBGR | São Paulo | maximum_temperature | Dec 26, 2026 | 6 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXHIGHCVHHH | Hong Kong | maximum_temperature | Dec 26, 2026 | 6 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXLOWCEBBR | Brussels | minimum_temperature | Dec 26, 2026 | 6 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXLOWCEDDB | Berlin | minimum_temperature | Dec 26, 2026 | 6 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXLOWCEGLL | London | minimum_temperature | Dec 26, 2026 | 6 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXLOWCEHAM | Amsterdam | minimum_temperature | Dec 26, 2026 | 6 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXLOWCLSGG | Geneva | minimum_temperature | Dec 26, 2026 | 6 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXLOWCLTFM | Istanbul | minimum_temperature | Dec 26, 2026 | 6 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXLOWCRJTT | Tokyo | minimum_temperature | Dec 26, 2026 | 6 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXLOWCRKSI | Seoul | minimum_temperature | Dec 26, 2026 | 6 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXLOWCSBGR | São Paulo | minimum_temperature | Dec 26, 2026 | 6 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXLOWCVHHH | Hong Kong | minimum_temperature | Dec 26, 2026 | 6 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINABQM | Albuquerque | rain | Jan 2027 | 7 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINATLM | Atlanta | rain | Jan 2027 | 7 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINAUSM | Austin | rain | Jan 2027 | 7 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINBOSM | Boston | rain | Jan 2027 | 7 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINCHIM | Chicago | rain | Jan 2027 | 7 | VERIFIED_NWS_STATION_RESEARCH_ALIAS | KORD | [NWS KORD](https://api.weather.gov/stations/KORD) |
| KXRAINCLLM | College Station | rain | Jan 2027 | 7 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINCLTM | Charlotte | rain | Jan 2027 | 7 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINCMHM | Columbus | rain | Jan 2027 | 7 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINDALM | Dallas | rain | Jan 2027 | 7 | VERIFIED_NWS_STATION_RESEARCH_ALIAS | KDFW | [NWS KDFW](https://api.weather.gov/stations/KDFW) |
| KXRAINDCM | Washington DC | rain | Jan 2027 | 7 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINDENM | Denver | rain | Jan 2027 | 7 | VERIFIED_NWS_STATION_RESEARCH_ALIAS | KDEN | [NWS KDEN](https://api.weather.gov/stations/KDEN) |
| KXRAINDTWM | Detroit | rain | Jan 2027 | 7 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINEWRM | Newark | rain | Jan 2027 | 7 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINHOUM | Houston | rain | Jan 2027 | 7 | VERIFIED_NWS_STATION_RESEARCH_ALIAS | KIAH | [NWS KIAH](https://api.weather.gov/stations/KIAH) |
| KXRAININDM | Indianapolis | rain | Jan 2027 | 7 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINLAXM | Los Angeles | rain | Jan 2027 | 7 | VERIFIED_NWS_STATION_RESEARCH_ALIAS | KLAX | [NWS KLAX](https://api.weather.gov/stations/KLAX) |
| KXRAINLEXM | Lexington | rain | Jan 2027 | 7 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINLVM | Las Vegas | rain | Jan 2027 | 7 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINMCIM | Kansas City | rain | Jan 2027 | 7 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINMIAM | Miami | rain | Jan 2027 | 7 | VERIFIED_NWS_STATION_RESEARCH_ALIAS | KMIA | [NWS KMIA](https://api.weather.gov/stations/KMIA) |
| KXRAINMINM | Minneapolis | rain | Jan 2027 | 7 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINMKEM | Milwaukee | rain | Jan 2027 | 7 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINNAPAM | Napa | rain_amount | January 2027 | 6 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINNOLAM | New Orleans | rain | Jan 2027 | 7 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINNYCM | NYC | rain | Jan 2027 | 7 | VERIFIED_NWS_STATION_RESEARCH_ALIAS | KNYC | [NWS KNYC](https://api.weather.gov/stations/KNYC) |
| KXRAINOKCM | Oklahoma City | rain | Jan 2027 | 7 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINORLM | Orlando | rain | Jan 2027 | 7 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINPHILM | Philadelphia | rain | Dec 2026 | 3 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINPHILM | Philadelphia | rain | Jan 2027 | 7 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINPHXM | Phoenix | rain | Jan 2027 | 7 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINPITM | Pittsburgh | rain | Jan 2027 | 7 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINPVDM | Providence | rain | Jan 2027 | 7 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINSATXM | San Antonio | rain | Jan 2027 | 7 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINSEAM | Seattle | rain | Jan 2027 | 7 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINSFOM | San Francisco | rain | Jan 2027 | 7 | VERIFIED_NWS_STATION_RESEARCH_ALIAS | KSFO | [NWS KSFO](https://api.weather.gov/stations/KSFO) |
| KXRAINSGFM | Springfield | rain | Jan 2027 | 7 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINSHARD2 | Albuquerque | rain | Dec 27, 2026 | 1 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINSHARD2 | Atlanta | rain | Dec 27, 2026 | 1 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINSHARD2 | Austin | rain | Dec 27, 2026 | 1 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINSHARD2 | Boston | rain | Dec 27, 2026 | 1 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINSHARD2 | Chicago | rain | Dec 27, 2026 | 1 | VERIFIED_NWS_STATION_RESEARCH_ALIAS | KORD | [NWS KORD](https://api.weather.gov/stations/KORD) |
| KXRAINSHARD2 | College Station | rain | Dec 27, 2026 | 1 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINSHARD2 | Columbus | rain | Dec 27, 2026 | 1 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINSHARD2 | Dallas | rain | Dec 27, 2026 | 1 | VERIFIED_NWS_STATION_RESEARCH_ALIAS | KDFW | [NWS KDFW](https://api.weather.gov/stations/KDFW) |
| KXRAINSHARD2 | Denver | rain | Dec 27, 2026 | 1 | VERIFIED_NWS_STATION_RESEARCH_ALIAS | KDEN | [NWS KDEN](https://api.weather.gov/stations/KDEN) |
| KXRAINSHARD2 | Detroit | rain | Dec 27, 2026 | 1 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINSHARD2 | Houston | rain | Dec 27, 2026 | 1 | VERIFIED_NWS_STATION_RESEARCH_ALIAS | KIAH | [NWS KIAH](https://api.weather.gov/stations/KIAH) |
| KXRAINSHARD2 | Indianapolis | rain | Dec 27, 2026 | 1 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINSHARD2 | Las Vegas | rain | Dec 27, 2026 | 1 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINSHARD2 | Lexington | rain | Dec 27, 2026 | 1 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINSHARD2 | Los Angeles | rain | Dec 27, 2026 | 1 | VERIFIED_NWS_STATION_RESEARCH_ALIAS | KLAX | [NWS KLAX](https://api.weather.gov/stations/KLAX) |
| KXRAINSHARD2 | Miami | rain | Dec 27, 2026 | 1 | VERIFIED_NWS_STATION_RESEARCH_ALIAS | KMIA | [NWS KMIA](https://api.weather.gov/stations/KMIA) |
| KXRAINSHARD2 | Milwaukee | rain | Dec 27, 2026 | 1 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINSHARD2 | Minneapolis | rain | Dec 27, 2026 | 1 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINSHARD2 | New Orleans | rain | Dec 27, 2026 | 1 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINSHARD2 | New York City | rain | Dec 27, 2026 | 1 | VERIFIED_NWS_STATION_RESEARCH_ALIAS | KNYC | [NWS KNYC](https://api.weather.gov/stations/KNYC) |
| KXRAINSHARD2 | Newark | rain | Dec 27, 2026 | 1 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINSHARD2 | Oklahoma City | rain | Dec 27, 2026 | 1 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINSHARD2 | Philadelphia | rain | Dec 27, 2026 | 1 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINSHARD2 | Phoenix | rain | Dec 27, 2026 | 1 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINSHARD2 | Pittsburgh | rain | Dec 27, 2026 | 1 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINSHARD2 | Providence | rain | Dec 27, 2026 | 1 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINSHARD2 | San Antonio | rain | Dec 27, 2026 | 1 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINSHARD2 | San Francisco | rain | Dec 27, 2026 | 1 | VERIFIED_NWS_STATION_RESEARCH_ALIAS | KSFO | [NWS KSFO](https://api.weather.gov/stations/KSFO) |
| KXRAINSHARD2 | Seattle | rain | Dec 27, 2026 | 1 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINSHARD2 | Springfield | rain | Dec 27, 2026 | 1 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINSHARD2 | St. Louis | rain | Dec 27, 2026 | 1 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINSHARD2 | Tampa | rain | Dec 27, 2026 | 1 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINSHARD2 | Trenton | rain | Dec 27, 2026 | 1 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINSHARD2 | Washington DC | rain | Dec 27, 2026 | 1 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINSHARD2 | West Palm Beach | rain | Dec 27, 2026 | 1 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINSLCM | Salt Lake City | rain | Jan 2027 | 7 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINSTLM | St. Louis | rain | Jan 2027 | 7 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINTPAM | Tampa | rain | Jan 2027 | 7 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINTTNM | Trenton | rain | Jan 2027 | 7 | UNMAPPED_NO_VERIFIED_STATION | — | — |
| KXRAINWPBM | West Palm Beach | rain | Jan 2027 | 7 | UNMAPPED_NO_VERIFIED_STATION | — | — |

## Verified NWS station registry

These eight records were checked against official NWS station endpoints on 2026-12-26. Aliases are explicit research inputs, not automatic settlement rules.

| Canonical city | Aliases | Station | NWS station name | Official endpoint |
|---|---|---|---|---|
| New York | New York, New York City, NYC | KNYC | New York City, Central Park | [NWS](https://api.weather.gov/stations/KNYC) |
| Chicago | Chicago | KORD | Chicago, Chicago-O'Hare International Airport | [NWS](https://api.weather.gov/stations/KORD) |
| Los Angeles | Los Angeles, LA | KLAX | Los Angeles, Los Angeles International Airport | [NWS](https://api.weather.gov/stations/KLAX) |
| Denver | Denver | KDEN | Denver, Denver International Airport | [NWS](https://api.weather.gov/stations/KDEN) |
| Miami | Miami | KMIA | Miami, Miami International Airport | [NWS](https://api.weather.gov/stations/KMIA) |
| Dallas/Fort Worth | Dallas, Dallas/Fort Worth, DFW | KDFW | Dallas/Fort Worth International Airport | [NWS](https://api.weather.gov/stations/KDFW) |
| Houston | Houston | KIAH | Houston Intercontinental Airport | [NWS](https://api.weather.gov/stations/KIAH) |
| San Francisco | San Francisco, SF | KSFO | San Francisco, San Francisco International Airport | [NWS](https://api.weather.gov/stations/KSFO) |

## Flagged for Review

Unresolved does not mean that a city is outside the NWS service area; it means this pack has no officially verified mapping for that city. No station was inferred from a ticker suffix.

| Series | City / ambiguity | Reason |
|---|---|---|
| KXHIGHCEBBR | Brussels | no explicit verified alias in the registry; ticker suffix was not used |
| KXHIGHCEDDB | Berlin | no explicit verified alias in the registry; ticker suffix was not used |
| KXHIGHCEGLL | London | no explicit verified alias in the registry; ticker suffix was not used |
| KXHIGHCEHAM | Amsterdam | no explicit verified alias in the registry; ticker suffix was not used |
| KXHIGHCLSGG | Geneva | no explicit verified alias in the registry; ticker suffix was not used |
| KXHIGHCLTFM | Istanbul | no explicit verified alias in the registry; ticker suffix was not used |
| KXHIGHCRJTT | Tokyo | no explicit verified alias in the registry; ticker suffix was not used |
| KXHIGHCRKSI | Seoul | no explicit verified alias in the registry; ticker suffix was not used |
| KXHIGHCSBGR | São Paulo | no explicit verified alias in the registry; ticker suffix was not used |
| KXHIGHCVHHH | Hong Kong | no explicit verified alias in the registry; ticker suffix was not used |
| KXLOWCEBBR | Brussels | no explicit verified alias in the registry; ticker suffix was not used |
| KXLOWCEDDB | Berlin | no explicit verified alias in the registry; ticker suffix was not used |
| KXLOWCEGLL | London | no explicit verified alias in the registry; ticker suffix was not used |
| KXLOWCEHAM | Amsterdam | no explicit verified alias in the registry; ticker suffix was not used |
| KXLOWCLSGG | Geneva | no explicit verified alias in the registry; ticker suffix was not used |
| KXLOWCLTFM | Istanbul | no explicit verified alias in the registry; ticker suffix was not used |
| KXLOWCRJTT | Tokyo | no explicit verified alias in the registry; ticker suffix was not used |
| KXLOWCRKSI | Seoul | no explicit verified alias in the registry; ticker suffix was not used |
| KXLOWCSBGR | São Paulo | no explicit verified alias in the registry; ticker suffix was not used |
| KXLOWCVHHH | Hong Kong | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINABQM | Albuquerque | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINATLM | Atlanta | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINAUSM | Austin | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINBOSM | Boston | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINCLLM | College Station | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINCLTM | Charlotte | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINCMHM | Columbus | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINDCM | Washington DC | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINDTWM | Detroit | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINEWRM | Newark | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAININDM | Indianapolis | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINLEXM | Lexington | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINLVM | Las Vegas | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINMCIM | Kansas City | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINMINM | Minneapolis | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINMKEM | Milwaukee | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINNAPAM | Napa | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINNOLAM | New Orleans | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINOKCM | Oklahoma City | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINORLM | Orlando | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINPHILM | Philadelphia | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINPHILM | Philadelphia | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINPHXM | Phoenix | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINPITM | Pittsburgh | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINPVDM | Providence | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINSATXM | San Antonio | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINSEAM | Seattle | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINSGFM | Springfield | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINSHARD2 | Albuquerque | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINSHARD2 | Atlanta | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINSHARD2 | Austin | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINSHARD2 | Boston | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINSHARD2 | College Station | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINSHARD2 | Columbus | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINSHARD2 | Detroit | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINSHARD2 | Indianapolis | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINSHARD2 | Las Vegas | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINSHARD2 | Lexington | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINSHARD2 | Milwaukee | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINSHARD2 | Minneapolis | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINSHARD2 | New Orleans | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINSHARD2 | Newark | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINSHARD2 | Oklahoma City | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINSHARD2 | Philadelphia | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINSHARD2 | Phoenix | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINSHARD2 | Pittsburgh | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINSHARD2 | Providence | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINSHARD2 | San Antonio | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINSHARD2 | Seattle | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINSHARD2 | Springfield | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINSHARD2 | St. Louis | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINSHARD2 | Tampa | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINSHARD2 | Trenton | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINSHARD2 | Washington DC | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINSHARD2 | West Palm Beach | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINSLCM | Salt Lake City | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINSTLM | St. Louis | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINTPAM | Tampa | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINTTNM | Trenton | no explicit verified alias in the registry; ticker suffix was not used |
| KXRAINWPBM | West Palm Beach | no explicit verified alias in the registry; ticker suffix was not used |

## Provenance and limitations

- Database: `data/savehumanity.db` (opened with SQLite `mode=ro`).
- Snapshot SHA-256: `586cd7a53d8d644aa9ad6da33f5cf15dd5ac6526d27cf7c8e875821e531908f4`.
- Stored market source values: kalshi_demo.
- Stored retrieval range (epoch seconds): 1798234861.5277624 to 1798283021.3218741.
- Registry: `weather_station_registry__sh7c39e1c3.json` (8 stations).
- This is a stored-snapshot audit, not a live Kalshi or NWS refresh. No price, forecast, actual-weather, trade, ROI, or outcome claim is made.
- NWS documentation states that observations are recorded at specific stations and that station IDs are required; see [NWS API documentation](https://www.weather.gov/documentation/services-web-api).
- Before any settlement or order use, review the exact Kalshi market rules and the relevant national meteorological source. International mappings are intentionally not fabricated here.

## Questions that would most improve the next research iteration

1. What exact station, city grid, or national network does each Kalshi weather contract name in `rules_primary`, and how are ties and missing observations settled?
2. Should a city forecast be compared with a city-center station, an airport ASOS station, or a gridded forecast? Which choice is specified by the contract rather than assumed?
3. Are temperatures in the market title Celsius or Fahrenheit, and how are fractional thresholds and inclusive boundaries interpreted?
4. For international series, which official national meteorological service and station identifier should be used, and what evidence is required before adding an alias?
5. How should forecast revision timestamps, observation retrieval timestamps, and delayed/quality-controlled NWS observations be aligned for an event study without look-ahead?
6. How should missing or delayed observations be handled so a market is never settled from a fabricated or stale value?

## Reproduction

Run from the repository root:

```bash
python savehumanity_7c39e1c3/weather_metadata__sh7c39e1c3.py \
  --db data/savehumanity.db \
  --output research/arena-7c39e1c3/weather_metadata_snapshot__sh7c39e1c3.json \
  --report research/arena-7c39e1c3/WEATHER_METADATA_REPORT__sh7c39e1c3.md
```

The command reads the DB read-only and writes only the two named session-local artifacts. Tests use temporary databases and synthetic rows clearly labeled as fixtures; they are not trading evidence.

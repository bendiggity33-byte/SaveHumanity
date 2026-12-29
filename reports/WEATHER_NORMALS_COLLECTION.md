# Weather normals collection (ERA5 -> rain-day climatology)

Built: 2026-12-29T04:05:59Z · UID h6a1f0d93c4 · source: Open-Meteo ERA5 archive
Years: 2017-2025 · requests: 180 · (city, month) normals stored: 15 · failures: 54

Rain-day threshold: 0.254 mm (0.01 in, NWS measurable precipitation). SE is a year-level block bootstrap (2000 resamples, fixed seed 20261229).

| city | month | p_rain_day | bootstrap SE | years |
|---|---|---|---|---|
| Albuquerque | 1 | 0.2437 | 0.0396 | 9 |
| Albuquerque | 12 | 0.1649 | 0.0292 | 9 |
| Atlanta | 1 | 0.4301 | 0.0308 | 9 |
| Atlanta | 12 | 0.4086 | 0.0365 | 9 |
| Austin | 1 | 0.3656 | 0.0285 | 9 |
| Austin | 12 | 0.3728 | 0.0343 | 9 |
| Boston | 1 | 0.4265 | 0.0327 | 9 |
| Boston | 12 | 0.4234 | 0.0272 | 8 |
| College Station | 12 | 0.3907 | 0.0369 | 9 |
| Columbus | 1 | 0.5341 | 0.0352 | 9 |
| Columbus | 12 | 0.4767 | 0.0226 | 9 |
| Dallas | 1 | 0.3118 | 0.0220 | 9 |
| Dallas | 12 | 0.3262 | 0.0335 | 9 |
| Denver | 1 | 0.2437 | 0.0276 | 9 |
| Denver | 12 | 0.1864 | 0.0143 | 9 |

## Failures (preserved, never hidden)

- {'city': 'Boston', 'month': 12, 'year': 2023, 'error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}
- {'city': 'Charlotte', 'month': 1, 'year': 2017, 'error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}
- {'city': 'Charlotte', 'month': 1, 'year': 2018, 'error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}
- {'city': 'Charlotte', 'month': 1, 'year': 2019, 'error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}
- {'city': 'Charlotte', 'month': 1, 'year': 2020, 'error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}
- {'city': 'Charlotte', 'month': 1, 'year': 2021, 'error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}
- {'city': 'Charlotte', 'month': 1, 'year': 2022, 'error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}
- {'city': 'Charlotte', 'month': 1, 'year': 2023, 'error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}
- {'city': 'Charlotte', 'month': 1, 'year': 2024, 'error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}
- {'city': 'Charlotte', 'month': 1, 'year': 2025, 'error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}
- {'city': 'Chicago', 'month': 1, 'year': 2017, 'error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}
- {'city': 'Chicago', 'month': 1, 'year': 2018, 'error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}
- {'city': 'Chicago', 'month': 1, 'year': 2019, 'error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}
- {'city': 'Chicago', 'month': 1, 'year': 2020, 'error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}
- {'city': 'Chicago', 'month': 1, 'year': 2021, 'error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}
- {'city': 'Chicago', 'month': 1, 'year': 2022, 'error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}
- {'city': 'Chicago', 'month': 1, 'year': 2023, 'error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}
- {'city': 'Chicago', 'month': 1, 'year': 2024, 'error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}
- {'city': 'Chicago', 'month': 1, 'year': 2025, 'error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}
- {'city': 'Chicago', 'month': 12, 'year': 2017, 'error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}
- {'city': 'Chicago', 'month': 12, 'year': 2018, 'error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}
- {'city': 'Chicago', 'month': 12, 'year': 2019, 'error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}
- {'city': 'Chicago', 'month': 12, 'year': 2020, 'error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}
- {'city': 'Chicago', 'month': 12, 'year': 2021, 'error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}
- {'city': 'Chicago', 'month': 12, 'year': 2022, 'error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}
- {'city': 'Chicago', 'month': 12, 'year': 2023, 'error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}
- {'city': 'Chicago', 'month': 12, 'year': 2024, 'error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}
- {'city': 'Chicago', 'month': 12, 'year': 2025, 'error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}
- {'city': 'College Station', 'month': 1, 'year': 2017, 'error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}
- {'city': 'College Station', 'month': 1, 'year': 2018, 'error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}
- {'city': 'College Station', 'month': 1, 'year': 2019, 'error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}
- {'city': 'College Station', 'month': 1, 'year': 2020, 'error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}
- {'city': 'College Station', 'month': 1, 'year': 2021, 'error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}
- {'city': 'College Station', 'month': 1, 'year': 2022, 'error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}
- {'city': 'Detroit', 'month': 1, 'year': 2017, 'error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}
- {'city': 'Detroit', 'month': 1, 'year': 2019, 'error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}
- {'city': 'Detroit', 'month': 1, 'year': 2022, 'error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}
- {'city': 'Detroit', 'month': 1, 'year': 2023, 'error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}
- {'city': 'Detroit', 'month': 1, 'year': 2024, 'error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}
- {'city': 'Albuquerque', 'observed_error': "HTTPSConnectionPool(host='archive-api.open-meteo.com', port=443): Read timed out. (read timeout=15.0)"}

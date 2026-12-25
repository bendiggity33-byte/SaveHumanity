# 04 — Weather markets investigation

**Question:** how do forecasts, forecast *revisions*, actuals and surprises
move Kalshi weather contract prices (e.g. KXHIGHNY daily-high bands)?

**Data model** (`src/savehumanity_ea3c7a92/weather.py`): forecast snapshots
`{event_ticker, issued_at_utc, forecast_high_f, market_price_usd}` + actuals
`{event_ticker: actual_high_f}`.

**Analyses produced every run:**
- Revision series per event: Δforecast vs Δprice between consecutive issues.
- `corr(|revision|, |price move|)` — near 1 = market tracks forecasts; near 0
  with big revisions = lagged/illiquid market; big price moves with no revision
  = non-forecast driver → must be flagged and a verified news URL attached
  (never invented; sharp-move scanner marks NEWS_LINK_REQUIRED).
- Final forecast error vs settled band: |actual − final forecast| tells whether
  the *final* price was anchored to a wrong forecast (forecast-risk premium
  opportunity) or the market correctly priced uncertainty.

**Trading implication to test (not assumed):** if revisions systematically
precede price moves by ≥1 snapshot, a revision-following rule is a candidate
strategy — it must be pre-registered (new STRAT-D) before any demo bet, with
settlement = Kalshi's stated source (e.g. Central Park station for NYC highs —
read each series' settlement source live; do not hard-code assumptions).

Sample-mode weather rows are synthetic (labelled SYN-…) and exist only to
verify the analysis code path.

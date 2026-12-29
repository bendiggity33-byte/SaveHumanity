# FLAGGED FOR REVIEW — current limitations

1. **Public exchange status moved.** The first authenticated probe received HTTP
   410 and safe error code `read_endpoint_moved` for `/exchange/status`. The
   authenticated balance GET returned 200; authentication is verified, but the
   public status endpoint is not used as a health gate.
2. **REST listings are not a real-time tick feed.** Kalshi documents short-lived
   response caching. Every collected row retains its response timestamp and the
   market's own `updated_time`; direct market/orderbook reads are separate evidence.
3. **Pagination may be incomplete.** The first canary used 5 open-market pages, 5
   event pages, 3 settled-market pages, and 2 historical-market pages. All four
   listing stages reached their caps. Direct markets without a matching event in
   the bounded event listing remain `unmapped`; no category is inferred from a
   ticker prefix. `complete_partial` or an error is never full universe coverage.
   The separate `/series` listing is complete and confirms all 13 requested category
   labels, but it does not make the capped open-market snapshot complete. Early
   sample-limited metadata/candlestick stages are not evidence of full coverage.
4. **Settlement is not independently verified.** Kalshi result/settlement/rules
   fields are preserved with provenance, but no external official final-score or
   weather source has yet been joined for these new records.
5. **No execution validation yet.** This segment has placed zero demo orders and
   made zero demo trades. Authentication and read-only collection do not verify
   order schema, fills, fees, settlement payout, or live strategy profitability.
6. **Historical coverage is bounded.** Historical markets are collected only up to
   the configured page cap; older data requires explicit pagination and cutoff
   provenance rather than inference.
7. **Credential handling.** Repository secrets are used only inside the isolated
   collector step. Sanitized artifacts and issue comments must remain free of key
   material and authentication response contents.

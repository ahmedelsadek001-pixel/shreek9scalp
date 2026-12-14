# XAUUSD historical Bid/Ask quote intake

This is the pre-replay intake contract for broker-supplied XAUUSD quote data. It is intentionally separate from the existing OHLCV dataset gate: OHLC bars cannot be promoted into tick Bid/Ask evidence.

## Canonical CSV shape

Required columns:

```csv
timestamp,bid,ask
2026-12-01T09:00:00.000+03:00,4200.10,4200.25
```

Optional columns are `last`, `volume`, and `flags`. Timestamps must be ISO-8601 with an explicit UTC offset. Preserve the broker's original export separately; do not rewrite it to this canonical form without retaining and hashing the original bytes and recording the transformation.

The parser is strict: positive finite Bid/Ask, Ask not below Bid, non-decreasing timestamps, no unknown columns, and an explicit expected server offset when the source manifest supplies one. Equal timestamps are retained because multiple ticks can share the export's timestamp resolution; their count is reported. No tick is silently sorted, deduplicated, interpolated, or forward-filled.

## Required source manifest (separate from the CSV)

Record at minimum:

- Broker legal/entity name, platform, server name, account environment (DEMO/REAL; never include account number or credentials), exact symbol.
- Export method and tool/version, export timestamp in UTC, requested start/end in UTC, actual first/last quote timestamps, and original file name.
- Timestamp semantics (UTC/server-local), server UTC-offset policy including DST transitions, and precision/resolution.
- Symbol digits, point/tick size, tick value, contract size, minimum volume, volume step, and trading sessions.
- Commission schedule, swap schedule, and any documented fees. Do not replace unknown values with zero.
- SHA-256 of the untouched original file, SHA-256 of any normalized derivative, row count, and any export warnings.
- Evidence of source access/ownership and permission to use the data.

Do not put account IDs, passwords, API keys, personal data, or terminal secrets in the manifest or repository.

## Intake vs authentication

A successful parser result establishes only that the supplied text meets the declared structural and quote-integrity rules. A SHA-256 digest establishes file identity, not origin. Broker provenance must be checked independently against the broker/platform export process and source metadata. Missing or unverifiable fields remain NOT VERIFIED and block empirical certification.

## Replay requirements (not implemented by this intake parser)

- BUY entry consumes Ask; BUY exit consumes Bid.
- SELL entry consumes Bid; SELL exit consumes Ask.
- Spread is the observed Ask-Bid at each execution timestamp, not a fixed constant.
- Quote freshness, gaps, session boundaries, latency, slippage, partial fills, commission and swap must be handled explicitly.
- Every replayed trade must reconcile reference decision price, executable quote, fill assumptions, gross P&L, each cost component, and net P&L.
- A quote replay result must bind to raw file hash, source manifest hash, code commit, strategy/configuration hash, and study specification hash.

## Safety boundary

This parser has no network, MT5, account, broker transport, or order-routing capability. Synthetic fixtures may test software behavior only and must never be reported as broker evidence. This document does not authorize a DEMO order, live order, release, or strategy promotion.

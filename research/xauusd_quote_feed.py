"""Strict, broker-neutral intake for historical XAUUSD Bid/Ask quote exports.

This module validates file structure and quote chronology only. It cannot prove
broker provenance, completeness, executable fills, or trading profitability.
It has no network, terminal, account, or order-routing access.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import datetime
from hashlib import sha256
from io import StringIO
from math import isfinite
from statistics import fmean
from typing import TextIO


REQUIRED_COLUMNS = frozenset({"timestamp", "bid", "ask"})
OPTIONAL_COLUMNS = frozenset({"last", "volume", "flags"})
ALLOWED_COLUMNS = REQUIRED_COLUMNS | OPTIONAL_COLUMNS


@dataclass(frozen=True)
class XAUUSDQuote:
    timestamp: datetime
    bid: float
    ask: float
    last: float | None = None
    volume: float | None = None
    flags: int | None = None

    @property
    def spread(self) -> float:
        return self.ask - self.bid


@dataclass(frozen=True)
class QuoteFeedAudit:
    row_count: int
    first_timestamp: datetime
    last_timestamp: datetime
    duplicate_timestamp_rows: int
    locked_quote_rows: int
    minimum_spread: float
    maximum_spread: float
    mean_spread: float
    raw_sha256: str
    timezone_offset_minutes: int | None


@dataclass(frozen=True)
class XAUUSDQuoteFeed:
    quotes: tuple[XAUUSDQuote, ...]
    audit: QuoteFeedAudit


def _number(value: str, field: str, row: int, *, positive: bool = False) -> float:
    try:
        parsed = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"row {row}: invalid {field}") from exc
    if not isfinite(parsed) or (positive and parsed <= 0) or (not positive and parsed < 0):
        qualifier = "finite and positive" if positive else "finite and non-negative"
        raise ValueError(f"row {row}: {field} must be {qualifier}")
    return parsed


def _timestamp(value: str, row: int) -> datetime:
    text = value.strip()
    if not text:
        raise ValueError(f"row {row}: timestamp is required")
    normalized = text[:-1] + "+00:00" if text.endswith("Z") else text
    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError as exc:
        raise ValueError(f"row {row}: invalid ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"row {row}: timestamp must include an explicit UTC offset")
    return parsed


def load_xauusd_bid_ask_csv(
    source: str | TextIO,
    *,
    expected_timezone_offset_minutes: int | None = None,
) -> XAUUSDQuoteFeed:
    """Parse canonical CSV text while preserving exact UTF-8 input identity.

    Required columns: timestamp,bid,ask. Optional columns: last,volume,flags.
    Timestamps must be timezone-aware and non-decreasing. Equal timestamps are
    retained and counted because feed timestamp resolution may group ticks.
    """
    if expected_timezone_offset_minutes is not None:
        if (
            type(expected_timezone_offset_minutes) is not int
            or not -14 * 60 <= expected_timezone_offset_minutes <= 14 * 60
        ):
            raise ValueError("expected timezone offset is outside the valid range")

    if hasattr(source, "read"):
        raw = source.read()
        if not isinstance(raw, str):
            raise ValueError("quote CSV stream must return text")
    elif isinstance(source, str):
        raw = source
    else:
        raise ValueError("source must be CSV text or a text stream")

    if not raw:
        raise ValueError("quote CSV is empty")

    reader = csv.DictReader(StringIO(raw))
    if reader.fieldnames is None:
        raise ValueError("quote CSV must contain a header")
    fields = tuple(field.strip() for field in reader.fieldnames if field is not None)
    if fields != tuple(reader.fieldnames):
        raise ValueError("quote CSV header names must not contain surrounding whitespace")
    if len(fields) != len(set(fields)):
        raise ValueError("quote CSV contains duplicate column names")
    field_set = set(fields)
    if not REQUIRED_COLUMNS.issubset(field_set) or not field_set.issubset(ALLOWED_COLUMNS):
        raise ValueError("quote CSV columns must contain timestamp,bid,ask and only supported optional columns")

    quotes: list[XAUUSDQuote] = []
    duplicate_timestamps = 0
    locked_quotes = 0
    previous: datetime | None = None
    spreads: list[float] = []

    for row_number, row in enumerate(reader, start=2):
        if None in row or any(value is None for value in row.values()):
            raise ValueError(f"row {row_number}: malformed column count")
        if any(not str(value).strip() for value in row.values()):
            raise ValueError(f"row {row_number}: empty field")

        timestamp = _timestamp(row["timestamp"], row_number)
        offset_seconds = int(timestamp.utcoffset().total_seconds())
        if offset_seconds % 60:
            raise ValueError(f"row {row_number}: UTC offset must use whole minutes")
        offset = offset_seconds // 60
        if expected_timezone_offset_minutes is not None and offset != expected_timezone_offset_minutes:
            raise ValueError(f"row {row_number}: timestamp offset does not match source manifest")
        if previous is not None:
            if timestamp < previous:
                raise ValueError(f"row {row_number}: timestamps are not monotonic")
            if timestamp == previous:
                duplicate_timestamps += 1
        previous = timestamp

        bid = _number(row["bid"], "bid", row_number, positive=True)
        ask = _number(row["ask"], "ask", row_number, positive=True)
        if ask < bid:
            raise ValueError(f"row {row_number}: crossed quote (ask below bid)")
        spread = ask - bid
        if spread == 0:
            locked_quotes += 1
        spreads.append(spread)

        last = _number(row["last"], "last", row_number, positive=True) if "last" in field_set else None
        volume = _number(row["volume"], "volume", row_number) if "volume" in field_set else None
        flags = None
        if "flags" in field_set:
            try:
                flags = int(row["flags"], 10)
            except ValueError as exc:
                raise ValueError(f"row {row_number}: flags must be an integer") from exc
            if flags < 0:
                raise ValueError(f"row {row_number}: flags must be non-negative")

        quotes.append(XAUUSDQuote(timestamp, bid, ask, last, volume, flags))

    if not quotes:
        raise ValueError("quote CSV contains no data rows")

    audit = QuoteFeedAudit(
        row_count=len(quotes),
        first_timestamp=quotes[0].timestamp,
        last_timestamp=quotes[-1].timestamp,
        duplicate_timestamp_rows=duplicate_timestamps,
        locked_quote_rows=locked_quotes,
        minimum_spread=min(spreads),
        maximum_spread=max(spreads),
        mean_spread=fmean(spreads),
        raw_sha256=sha256(raw.encode("utf-8")).hexdigest(),
        timezone_offset_minutes=expected_timezone_offset_minutes,
    )
    return XAUUSDQuoteFeed(tuple(quotes), audit)

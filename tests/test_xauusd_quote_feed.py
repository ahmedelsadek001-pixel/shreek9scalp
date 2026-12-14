from hashlib import sha256
from io import StringIO

import pytest

from research.xauusd_quote_feed import load_xauusd_bid_ask_csv


def test_loads_bid_ask_quotes_and_fingerprints_exact_input():
    raw = (
        "timestamp,bid,ask,last,volume,flags\n"
        "2026-12-01T09:00:00+03:00,4200.10,4200.25,4200.20,2.0,6\n"
        "2026-12-01T09:00:00+03:00,4200.12,4200.27,4200.25,1.0,2\n"
        "2026-12-01T09:00:01+03:00,4200.11,4200.26,4200.15,0.0,4\n"
    )
    feed = load_xauusd_bid_ask_csv(
        StringIO(raw), expected_timezone_offset_minutes=180
    )
    assert len(feed.quotes) == 3
    assert feed.quotes[0].spread == pytest.approx(0.15)
    assert feed.audit.duplicate_timestamp_rows == 1
    assert feed.audit.minimum_spread == pytest.approx(0.15)
    assert feed.audit.maximum_spread == pytest.approx(0.15)
    assert feed.audit.raw_sha256 == sha256(raw.encode("utf-8")).hexdigest()
    assert feed.audit.timezone_offset_minutes == 180


def test_rejects_naive_timestamps_and_offset_mismatch():
    with pytest.raises(ValueError, match="explicit UTC offset"):
        load_xauusd_bid_ask_csv("timestamp,bid,ask\n2026-12-01T09:00:00,1,2\n")
    with pytest.raises(ValueError, match="does not match"):
        load_xauusd_bid_ask_csv(
            "timestamp,bid,ask\n2026-12-01T09:00:00Z,1,2\n",
            expected_timezone_offset_minutes=180,
        )


@pytest.mark.parametrize(
    "row, message",
    [
        ("2026-12-01T09:00:00Z,0,2", "positive"),
        ("2026-12-01T09:00:00Z,2,1", "crossed quote"),
        ("2026-12-01T09:00:00Z,1,nan", "finite and positive"),
        ("2026-12-01T09:00:00Z,1,2,-1", "non-negative"),
    ],
)
def test_rejects_invalid_quote_values(row, message):
    header = "timestamp,bid,ask" + (",volume" if row.count(",") == 3 else "")
    with pytest.raises(ValueError, match=message):
        load_xauusd_bid_ask_csv(header + "\n" + row + "\n")


def test_rejects_out_of_order_ticks_but_preserves_equal_timestamps():
    raw = (
        "timestamp,bid,ask\n"
        "2026-12-01T09:00:01Z,1,2\n"
        "2026-12-01T09:00:00Z,1,2\n"
    )
    with pytest.raises(ValueError, match="not monotonic"):
        load_xauusd_bid_ask_csv(raw)


def test_rejects_unknown_or_duplicate_columns_and_empty_rows():
    with pytest.raises(ValueError, match="surrounding whitespace"):
        load_xauusd_bid_ask_csv("timestamp, bid,ask\n2026-12-01T09:00:00Z,1,2\n")
    with pytest.raises(ValueError, match="supported optional columns"):
        load_xauusd_bid_ask_csv("timestamp,bid,ask,magic\n2026-12-01T09:00:00Z,1,2,3\n")
    with pytest.raises(ValueError, match="duplicate column"):
        load_xauusd_bid_ask_csv("timestamp,bid,ask,bid\n2026-12-01T09:00:00Z,1,2,1\n")
    with pytest.raises(ValueError, match="empty field"):
        load_xauusd_bid_ask_csv("timestamp,bid,ask\n2026-12-01T09:00:00Z,1,\n")


def test_rejects_invalid_flags_and_timezone_policy():
    with pytest.raises(ValueError, match="flags must be an integer"):
        load_xauusd_bid_ask_csv(
            "timestamp,bid,ask,flags\n2026-12-01T09:00:00Z,1,2,nope\n"
        )
    with pytest.raises(ValueError, match="valid range"):
        load_xauusd_bid_ask_csv(
            "timestamp,bid,ask\n2026-12-01T09:00:00Z,1,2\n",
            expected_timezone_offset_minutes=900,
        )


def test_rejects_empty_feed_and_non_text_stream():
    with pytest.raises(ValueError, match="no data rows"):
        load_xauusd_bid_ask_csv("timestamp,bid,ask\n")

    class BinaryStream:
        def read(self):
            return b"timestamp,bid,ask\n"

    with pytest.raises(ValueError, match="return text"):
        load_xauusd_bid_ask_csv(BinaryStream())


def test_rejects_timezone_offsets_with_second_precision():
    with pytest.raises(ValueError, match="whole minutes"):
        load_xauusd_bid_ask_csv(
            "timestamp,bid,ask\n2026-12-01T09:00:00+00:00:30,1,2\n"
        )

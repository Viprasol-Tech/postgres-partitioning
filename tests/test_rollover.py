"""Offline tests for monthly rollover and retention logic.

Part of Postgres Partitioning by Viprasol Tech Private Limited (https://viprasol.com).
"""

from __future__ import annotations

from datetime import date

import pytest

from pg_partitioning import rollover


def test_month_bounds_normal() -> None:
    start, end = rollover.month_bounds(2025, 1)
    assert start == date(2025, 1, 1)
    assert end == date(2025, 2, 1)


def test_month_bounds_december_wraps() -> None:
    _start, end = rollover.month_bounds(2025, 12)
    assert end == date(2026, 1, 1)


def test_month_bounds_invalid() -> None:
    with pytest.raises(ValueError, match="month must be"):
        rollover.month_bounds(2025, 13)


def test_partition_name_format() -> None:
    assert rollover.monthly_partition_name("events", 2025, 3) == "events_y2025m03"


def test_monthly_ranges_count_and_order() -> None:
    ranges = rollover.monthly_ranges("events", 2025, 11, 4)
    assert [r.name for r in ranges] == [
        "events_y2025m11",
        "events_y2025m12",
        "events_y2026m01",
        "events_y2026m02",
    ]
    assert ranges[2].start == date(2026, 1, 1)
    assert ranges[2].end == date(2026, 2, 1)


def test_monthly_ranges_invalid_count() -> None:
    with pytest.raises(ValueError, match="count must be positive"):
        rollover.monthly_ranges("e", 2025, 1, 0)


def test_retention_picks_old_partitions() -> None:
    ranges = rollover.monthly_ranges("events", 2025, 1, 12)
    targets = rollover.retention_targets(ranges, today=date(2025, 6, 15), keep_months=3)
    # keep_months=3 from June -> cutoff is 2025-03-01; partitions ending <= that.
    names = [r.name for r in targets]
    assert names == ["events_y2025m01", "events_y2025m02"]


def test_retention_keep_zero_drops_all_past() -> None:
    ranges = rollover.monthly_ranges("events", 2025, 1, 6)
    targets = rollover.retention_targets(ranges, today=date(2025, 4, 10), keep_months=0)
    # cutoff = 2025-04-01; Jan, Feb, Mar all end on/before that.
    assert [r.name for r in targets] == [
        "events_y2025m01",
        "events_y2025m02",
        "events_y2025m03",
    ]


def test_retention_negative_raises() -> None:
    with pytest.raises(ValueError, match="keep_months must be"):
        rollover.retention_targets([], today=date(2025, 1, 1), keep_months=-1)

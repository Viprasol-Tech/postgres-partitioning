"""Time-based monthly rollover and retention helpers.

Part of Postgres Partitioning by Viprasol Tech Private Limited (https://viprasol.com).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date


def _add_month(d: date) -> date:
    """Return the first day of the month after ``d``'s month."""
    if d.month == 12:
        return date(d.year + 1, 1, 1)
    return date(d.year, d.month + 1, 1)


def month_bounds(year: int, month: int) -> tuple[date, date]:
    """Return the inclusive lower and exclusive upper bound for a month.

    Args:
        year: Four-digit year.
        month: Month, 1-12.

    Returns:
        ``(first_day, first_day_of_next_month)``.

    Raises:
        ValueError: If ``month`` is outside 1-12.
    """
    if not 1 <= month <= 12:
        raise ValueError("month must be in 1..12")
    start = date(year, month, 1)
    return start, _add_month(start)


def monthly_partition_name(prefix: str, year: int, month: int) -> str:
    """Return a deterministic partition name like ``events_y2025m01``.

    Args:
        prefix: Logical table prefix.
        year: Four-digit year.
        month: Month, 1-12.

    Returns:
        ``f"{prefix}_y{year}m{month:02d}"``.
    """
    if not 1 <= month <= 12:
        raise ValueError("month must be in 1..12")
    return f"{prefix}_y{year:04d}m{month:02d}"


@dataclass(frozen=True)
class MonthlyRange:
    """A single monthly partition's name and half-open date bounds."""

    name: str
    start: date
    end: date


def monthly_ranges(
    prefix: str,
    start_year: int,
    start_month: int,
    count: int,
) -> list[MonthlyRange]:
    """Generate ``count`` consecutive monthly ranges from a start month.

    Args:
        prefix: Logical table prefix used for partition names.
        start_year: Starting four-digit year.
        start_month: Starting month, 1-12.
        count: Number of months to generate; must be positive.

    Returns:
        A list of :class:`MonthlyRange` in chronological order.

    Raises:
        ValueError: If ``count`` is not positive.
    """
    if count <= 0:
        raise ValueError("count must be positive")
    ranges: list[MonthlyRange] = []
    cursor = date(start_year, start_month, 1)
    for _ in range(count):
        end = _add_month(cursor)
        ranges.append(
            MonthlyRange(
                name=monthly_partition_name(prefix, cursor.year, cursor.month),
                start=cursor,
                end=end,
            )
        )
        cursor = end
    return ranges


def retention_targets(
    ranges: list[MonthlyRange],
    *,
    today: date,
    keep_months: int,
) -> list[MonthlyRange]:
    """Select partitions whose data is older than the retention window.

    A partition is a drop target when its exclusive ``end`` bound is on or
    before the cutoff (first day of the month ``keep_months`` ago).

    Args:
        ranges: Candidate monthly ranges.
        today: Reference "now" date.
        keep_months: Number of recent months to retain; must be >= 0.

    Returns:
        Ranges eligible for dropping, in chronological order.

    Raises:
        ValueError: If ``keep_months`` is negative.
    """
    if keep_months < 0:
        raise ValueError("keep_months must be >= 0")
    cutoff = date(today.year, today.month, 1)
    for _ in range(keep_months):
        # Walk backwards keep_months full months.
        if cutoff.month == 1:
            cutoff = date(cutoff.year - 1, 12, 1)
        else:
            cutoff = date(cutoff.year, cutoff.month - 1, 1)
    return sorted(
        (r for r in ranges if r.end <= cutoff),
        key=lambda r: r.start,
    )

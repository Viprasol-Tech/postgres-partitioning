"""Offline demo: generate partitioning DDL with no database required.

Part of Postgres Partitioning by Viprasol Tech Private Limited (https://viprasol.com).

Run with: python examples/demo.py
"""

from __future__ import annotations

from datetime import date

from pg_partitioning import PartitionManager, PartitionSpec
from pg_partitioning.rollover import monthly_ranges


def main() -> None:
    spec = PartitionSpec(
        table="events",
        columns_sql=(
            "id bigint GENERATED ALWAYS AS IDENTITY, "
            "ts timestamptz NOT NULL, payload jsonb"
        ),
        partition_by=["ts"],
        strategy="range",
    )
    mgr = PartitionManager(spec=spec)

    print("-- Parent table")
    print(mgr.create_parent_ddl())
    print()

    print("-- Six months of partitions")
    for stmt in mgr.monthly_rollover_ddl(start_year=2025, start_month=1, count=6):
        print(stmt)
    print()

    print("-- Retention: drop anything older than 3 months as of 2025-06-15")
    ranges = monthly_ranges("events", 2025, 1, 6)
    for stmt in mgr.retention_drop_ddl(ranges, today=date(2025, 6, 15), keep_months=3):
        print(stmt)


if __name__ == "__main__":
    main()

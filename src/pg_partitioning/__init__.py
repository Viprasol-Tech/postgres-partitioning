"""Postgres Partitioning toolkit.

Part of Postgres Partitioning by Viprasol Tech Private Limited (https://viprasol.com).
"""

from __future__ import annotations

from pg_partitioning.ddl import (
    hash_partition,
    hash_partitioned_table,
    list_partition,
    list_partitioned_table,
    range_partition,
    range_partitioned_table,
)
from pg_partitioning.identifiers import quote_identifier, quote_literal
from pg_partitioning.manager import PartitionManager, PartitionSpec
from pg_partitioning.rollover import (
    MonthlyRange,
    month_bounds,
    monthly_partition_name,
    monthly_ranges,
    retention_targets,
)

__version__ = "0.1.0"

__all__ = [
    "MonthlyRange",
    "PartitionManager",
    "PartitionSpec",
    "__version__",
    "hash_partition",
    "hash_partitioned_table",
    "list_partition",
    "list_partitioned_table",
    "month_bounds",
    "monthly_partition_name",
    "monthly_ranges",
    "quote_identifier",
    "quote_literal",
    "range_partition",
    "range_partitioned_table",
    "retention_targets",
]

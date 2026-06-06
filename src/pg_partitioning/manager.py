"""PartitionManager: orchestrates partition lifecycle DDL.

Part of Postgres Partitioning by Viprasol Tech Private Limited (https://viprasol.com).

The manager produces SQL statements and, optionally, executes them against a
psycopg connection. ``psycopg`` is imported lazily so the toolkit and its tests
run fully offline.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import date
from typing import Any, Protocol

from pg_partitioning.ddl import (
    hash_partition,
    hash_partitioned_table,
    list_partition,
    list_partitioned_table,
    range_partition,
    range_partitioned_table,
)
from pg_partitioning.identifiers import quote_identifier
from pg_partitioning.rollover import (
    MonthlyRange,
    monthly_ranges,
    retention_targets,
)


class _Executable(Protocol):
    """Minimal interface satisfied by a psycopg connection."""

    def execute(self, query: str) -> Any: ...


@dataclass(frozen=True)
class PartitionSpec:
    """Declarative description of a partitioned parent table.

    Args:
        table: Parent table name (may include schema).
        columns_sql: Raw column definition body for the parent.
        partition_by: Partition key column(s).
        strategy: One of ``"range"``, ``"list"``, ``"hash"``.
    """

    table: str
    columns_sql: str
    partition_by: Sequence[str]
    strategy: str = "range"

    def __post_init__(self) -> None:
        if self.strategy not in ("range", "list", "hash"):
            raise ValueError(f"unknown strategy: {self.strategy!r}")


@dataclass
class PartitionManager:
    """Generate and optionally apply partition lifecycle DDL.

    Args:
        spec: The parent table specification.
        conn: Optional psycopg-like connection. When ``None`` (default), the
            manager is purely a DDL generator and runs offline.
    """

    spec: PartitionSpec
    conn: _Executable | None = None
    _emitted: list[str] = field(default_factory=list, init=False, repr=False)

    # -- parent ----------------------------------------------------------------
    def create_parent_ddl(self) -> str:
        """Return the ``CREATE TABLE ... PARTITION BY`` statement for the parent."""
        builders = {
            "range": range_partitioned_table,
            "list": list_partitioned_table,
            "hash": hash_partitioned_table,
        }
        builder = builders[self.spec.strategy]
        return builder(self.spec.table, self.spec.columns_sql, self.spec.partition_by)

    # -- range children --------------------------------------------------------
    def create_range_partition_ddl(
        self, name: str, *, from_value: str, to_value: str
    ) -> str:
        """Return DDL creating a range child partition of the parent."""
        return range_partition(
            self.spec.table, name, from_value=from_value, to_value=to_value
        )

    def create_list_partition_ddl(self, name: str, *, values: Sequence[str]) -> str:
        """Return DDL creating a list child partition of the parent."""
        return list_partition(self.spec.table, name, values=values)

    def create_hash_partition_ddl(
        self, name: str, *, modulus: int, remainder: int
    ) -> str:
        """Return DDL creating a hash child partition of the parent."""
        return hash_partition(self.spec.table, name, modulus=modulus, remainder=remainder)

    # -- attach / detach / drop ------------------------------------------------
    def attach_partition_ddl(self, name: str, *, from_value: str, to_value: str) -> str:
        """Return ``ALTER TABLE ... ATTACH PARTITION`` DDL for a range bound."""
        return (
            f"ALTER TABLE {quote_identifier(self.spec.table)} "
            f"ATTACH PARTITION {quote_identifier(name)} "
            f"FOR VALUES FROM ({from_value}) TO ({to_value});"
        )

    def detach_partition_ddl(self, name: str, *, concurrently: bool = False) -> str:
        """Return ``ALTER TABLE ... DETACH PARTITION`` DDL."""
        suffix = " CONCURRENTLY" if concurrently else ""
        return (
            f"ALTER TABLE {quote_identifier(self.spec.table)} "
            f"DETACH PARTITION {quote_identifier(name)}{suffix};"
        )

    def drop_partition_ddl(self, name: str, *, if_exists: bool = True) -> str:
        """Return ``DROP TABLE`` DDL for a child partition."""
        guard = "IF EXISTS " if if_exists else ""
        return f"DROP TABLE {guard}{quote_identifier(name)};"

    # -- monthly rollover ------------------------------------------------------
    def monthly_rollover_ddl(
        self, *, start_year: int, start_month: int, count: int
    ) -> list[str]:
        """Return DDL for ``count`` consecutive monthly range partitions.

        Only valid for the ``range`` strategy.
        """
        if self.spec.strategy != "range":
            raise ValueError("monthly rollover requires the range strategy")
        prefix = self.spec.table.split(".")[-1]
        statements: list[str] = []
        for r in monthly_ranges(prefix, start_year, start_month, count):
            statements.append(
                self.create_range_partition_ddl(
                    r.name,
                    from_value=f"'{r.start.isoformat()}'",
                    to_value=f"'{r.end.isoformat()}'",
                )
            )
        return statements

    def retention_drop_ddl(
        self,
        ranges: list[MonthlyRange],
        *,
        today: date,
        keep_months: int,
    ) -> list[str]:
        """Return DROP DDL for monthly partitions older than the retention window."""
        targets = retention_targets(ranges, today=today, keep_months=keep_months)
        return [self.drop_partition_ddl(r.name) for r in targets]

    # -- execution -------------------------------------------------------------
    def apply(self, statements: str | Sequence[str]) -> list[str]:
        """Execute one or more statements against the configured connection.

        Args:
            statements: A single SQL string or a sequence of them.

        Returns:
            The list of statements that were executed.

        Raises:
            RuntimeError: If no connection was configured.
        """
        if self.conn is None:
            raise RuntimeError(
                "PartitionManager has no connection; pass conn= to apply DDL"
            )
        items = [statements] if isinstance(statements, str) else list(statements)
        for sql in items:
            self.conn.execute(sql)
            self._emitted.append(sql)
        return items

    @property
    def emitted(self) -> list[str]:
        """Statements executed so far via :meth:`apply` (useful for auditing)."""
        return list(self._emitted)

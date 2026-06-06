"""DDL generators for range, list, and hash partitioning.

Part of Postgres Partitioning by Viprasol Tech Private Limited (https://viprasol.com).

All functions return plain SQL strings and never touch a database, so they
can be unit-tested fully offline.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence

from pg_partitioning.identifiers import quote_identifier, quote_literal


def _columns_clause(columns: Sequence[str]) -> str:
    if not columns:
        raise ValueError("at least one partition key column is required")
    return ", ".join(quote_identifier(c) for c in columns)


def range_partitioned_table(
    table: str,
    columns_sql: str,
    partition_by: Sequence[str],
) -> str:
    """Build ``CREATE TABLE ... PARTITION BY RANGE`` DDL.

    Args:
        table: Parent table name (may include schema).
        columns_sql: Raw column definition body, e.g. ``"id bigint, ts timestamptz"``.
        partition_by: One or more partition key columns.

    Returns:
        A ``CREATE TABLE`` statement ending with a semicolon.
    """
    keys = _columns_clause(partition_by)
    return (
        f"CREATE TABLE {quote_identifier(table)} (\n"
        f"    {columns_sql}\n"
        f") PARTITION BY RANGE ({keys});"
    )


def list_partitioned_table(
    table: str,
    columns_sql: str,
    partition_by: Sequence[str],
) -> str:
    """Build ``CREATE TABLE ... PARTITION BY LIST`` DDL."""
    keys = _columns_clause(partition_by)
    return (
        f"CREATE TABLE {quote_identifier(table)} (\n"
        f"    {columns_sql}\n"
        f") PARTITION BY LIST ({keys});"
    )


def hash_partitioned_table(
    table: str,
    columns_sql: str,
    partition_by: Sequence[str],
) -> str:
    """Build ``CREATE TABLE ... PARTITION BY HASH`` DDL."""
    keys = _columns_clause(partition_by)
    return (
        f"CREATE TABLE {quote_identifier(table)} (\n"
        f"    {columns_sql}\n"
        f") PARTITION BY HASH ({keys});"
    )


def range_partition(
    parent: str,
    name: str,
    *,
    from_value: str,
    to_value: str,
) -> str:
    """Build a ``CREATE TABLE ... PARTITION OF ... FOR VALUES FROM ... TO`` statement.

    Bounds are passed through verbatim so callers can use expressions like
    ``'2025-01-01'`` or ``MINVALUE``/``MAXVALUE``.

    Args:
        parent: Parent partitioned table.
        name: New partition's table name.
        from_value: Inclusive lower bound expression.
        to_value: Exclusive upper bound expression.

    Returns:
        A ``CREATE TABLE`` statement.
    """
    return (
        f"CREATE TABLE {quote_identifier(name)} "
        f"PARTITION OF {quote_identifier(parent)} "
        f"FOR VALUES FROM ({from_value}) TO ({to_value});"
    )


def list_partition(
    parent: str,
    name: str,
    *,
    values: Iterable[str],
) -> str:
    """Build a ``LIST`` child partition: ``FOR VALUES IN (...)``.

    Args:
        parent: Parent partitioned table.
        name: New partition's table name.
        values: String values for the ``IN`` list; each is quoted as a literal.

    Returns:
        A ``CREATE TABLE`` statement.
    """
    items = list(values)
    if not items:
        raise ValueError("list partition requires at least one value")
    rendered = ", ".join(quote_literal(v) for v in items)
    return (
        f"CREATE TABLE {quote_identifier(name)} "
        f"PARTITION OF {quote_identifier(parent)} "
        f"FOR VALUES IN ({rendered});"
    )


def hash_partition(
    parent: str,
    name: str,
    *,
    modulus: int,
    remainder: int,
) -> str:
    """Build a ``HASH`` child partition: ``FOR VALUES WITH (MODULUS ..., REMAINDER ...)``.

    Args:
        parent: Parent partitioned table.
        name: New partition's table name.
        modulus: Hash modulus; must be positive.
        remainder: Remainder; must satisfy ``0 <= remainder < modulus``.

    Returns:
        A ``CREATE TABLE`` statement.

    Raises:
        ValueError: If modulus/remainder are out of range.
    """
    if modulus <= 0:
        raise ValueError("modulus must be positive")
    if not 0 <= remainder < modulus:
        raise ValueError("remainder must satisfy 0 <= remainder < modulus")
    return (
        f"CREATE TABLE {quote_identifier(name)} "
        f"PARTITION OF {quote_identifier(parent)} "
        f"FOR VALUES WITH (MODULUS {modulus}, REMAINDER {remainder});"
    )

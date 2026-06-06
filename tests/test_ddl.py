"""Offline tests for DDL generators.

Part of Postgres Partitioning by Viprasol Tech Private Limited (https://viprasol.com).
"""

from __future__ import annotations

import pytest

from pg_partitioning import ddl


def test_range_partitioned_table() -> None:
    sql = ddl.range_partitioned_table("events", "id bigint, ts timestamptz", ["ts"])
    assert sql.startswith('CREATE TABLE "events" (')
    assert sql.endswith('PARTITION BY RANGE ("ts");')


def test_list_partitioned_table() -> None:
    sql = ddl.list_partitioned_table("sales", "id bigint, region text", ["region"])
    assert 'PARTITION BY LIST ("region");' in sql


def test_hash_partitioned_table() -> None:
    sql = ddl.hash_partitioned_table("users", "id bigint", ["id"])
    assert 'PARTITION BY HASH ("id");' in sql


def test_range_partition_bounds() -> None:
    sql = ddl.range_partition(
        "events", "events_2025_01", from_value="'2025-01-01'", to_value="'2025-02-01'"
    )
    assert (
        sql == 'CREATE TABLE "events_2025_01" PARTITION OF "events" '
        "FOR VALUES FROM ('2025-01-01') TO ('2025-02-01');"
    )


def test_list_partition_quotes_values() -> None:
    sql = ddl.list_partition("sales", "sales_emea", values=["DE", "FR"])
    assert "FOR VALUES IN ('DE', 'FR');" in sql


def test_list_partition_escapes_quote() -> None:
    sql = ddl.list_partition("t", "p", values=["O'Brien"])
    assert "'O''Brien'" in sql


def test_list_partition_empty_raises() -> None:
    with pytest.raises(ValueError, match="at least one value"):
        ddl.list_partition("t", "p", values=[])


def test_hash_partition() -> None:
    sql = ddl.hash_partition("users", "users_p0", modulus=4, remainder=0)
    assert "FOR VALUES WITH (MODULUS 4, REMAINDER 0);" in sql


def test_hash_partition_invalid_modulus() -> None:
    with pytest.raises(ValueError, match="modulus must be positive"):
        ddl.hash_partition("u", "p", modulus=0, remainder=0)


def test_hash_partition_invalid_remainder() -> None:
    with pytest.raises(ValueError, match="remainder must satisfy"):
        ddl.hash_partition("u", "p", modulus=4, remainder=4)


def test_schema_qualified_identifier() -> None:
    sql = ddl.range_partitioned_table("public.events", "id bigint", ["id"])
    assert 'CREATE TABLE "public"."events"' in sql


def test_empty_partition_by_raises() -> None:
    with pytest.raises(ValueError, match="at least one partition key"):
        ddl.range_partitioned_table("t", "id bigint", [])

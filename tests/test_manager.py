"""Offline tests for PartitionManager.

Part of Postgres Partitioning by Viprasol Tech Private Limited (https://viprasol.com).
"""

from __future__ import annotations

from datetime import date

import pytest

from pg_partitioning import PartitionManager, PartitionSpec
from pg_partitioning.rollover import monthly_ranges


class FakeConn:
    """Minimal psycopg-like stub recording executed SQL."""

    def __init__(self) -> None:
        self.calls: list[str] = []

    def execute(self, query: str) -> None:
        self.calls.append(query)


def _range_mgr(conn: FakeConn | None = None) -> PartitionManager:
    spec = PartitionSpec(
        table="events",
        columns_sql="id bigint, ts timestamptz",
        partition_by=["ts"],
        strategy="range",
    )
    return PartitionManager(spec=spec, conn=conn)


def test_create_parent_ddl_range() -> None:
    assert 'PARTITION BY RANGE ("ts");' in _range_mgr().create_parent_ddl()


def test_unknown_strategy_rejected() -> None:
    with pytest.raises(ValueError, match="unknown strategy"):
        PartitionSpec(
            table="t", columns_sql="id bigint", partition_by=["id"], strategy="x"
        )


def test_attach_and_detach() -> None:
    mgr = _range_mgr()
    attach = mgr.attach_partition_ddl(
        "events_2025_01", from_value="'2025-01-01'", to_value="'2025-02-01'"
    )
    assert 'ATTACH PARTITION "events_2025_01"' in attach
    detach = mgr.detach_partition_ddl("events_2025_01", concurrently=True)
    assert detach.endswith('DETACH PARTITION "events_2025_01" CONCURRENTLY;')


def test_drop_partition_if_exists() -> None:
    mgr = _range_mgr()
    assert mgr.drop_partition_ddl("p") == 'DROP TABLE IF EXISTS "p";'
    assert mgr.drop_partition_ddl("p", if_exists=False) == 'DROP TABLE "p";'


def test_monthly_rollover_names_and_bounds() -> None:
    mgr = _range_mgr()
    stmts = mgr.monthly_rollover_ddl(start_year=2025, start_month=1, count=3)
    assert len(stmts) == 3
    assert '"events_y2025m01"' in stmts[0]
    assert "FROM ('2025-01-01') TO ('2025-02-01')" in stmts[0]
    assert "FROM ('2025-03-01') TO ('2025-04-01')" in stmts[2]


def test_monthly_rollover_keeps_parent_schema() -> None:
    spec = PartitionSpec(
        table="analytics.events",
        columns_sql="id bigint, ts timestamptz",
        partition_by=["ts"],
    )
    mgr = PartitionManager(spec=spec)
    (create,) = mgr.monthly_rollover_ddl(start_year=2025, start_month=1, count=1)
    assert create.startswith(
        'CREATE TABLE "analytics"."events_y2025m01" PARTITION OF "analytics"."events" '
    )
    # Retention over the same table must target the partition that was created.
    ranges = monthly_ranges(spec.table, 2025, 1, 1)
    drops = mgr.retention_drop_ddl(ranges, today=date(2025, 6, 15), keep_months=3)
    assert drops == ['DROP TABLE IF EXISTS "analytics"."events_y2025m01";']


def test_monthly_rollover_requires_range() -> None:
    spec = PartitionSpec(
        table="u", columns_sql="id bigint", partition_by=["id"], strategy="hash"
    )
    mgr = PartitionManager(spec=spec)
    with pytest.raises(ValueError, match="requires the range strategy"):
        mgr.monthly_rollover_ddl(start_year=2025, start_month=1, count=1)


def test_retention_drop_ddl() -> None:
    mgr = _range_mgr()
    ranges = monthly_ranges("events", 2025, 1, 12)
    drops = mgr.retention_drop_ddl(ranges, today=date(2025, 6, 15), keep_months=3)
    assert drops == [
        'DROP TABLE IF EXISTS "events_y2025m01";',
        'DROP TABLE IF EXISTS "events_y2025m02";',
    ]


def test_apply_executes_and_records() -> None:
    conn = FakeConn()
    mgr = _range_mgr(conn)
    stmts = mgr.monthly_rollover_ddl(start_year=2025, start_month=1, count=2)
    applied = mgr.apply(stmts)
    assert conn.calls == stmts
    assert mgr.emitted == stmts
    assert applied == stmts


def test_apply_without_conn_raises() -> None:
    mgr = _range_mgr()
    with pytest.raises(RuntimeError, match="no connection"):
        mgr.apply("SELECT 1;")


def test_hash_children() -> None:
    spec = PartitionSpec(
        table="users", columns_sql="id bigint", partition_by=["id"], strategy="hash"
    )
    mgr = PartitionManager(spec=spec)
    sql = mgr.create_hash_partition_ddl("users_p0", modulus=4, remainder=0)
    assert "MODULUS 4, REMAINDER 0" in sql

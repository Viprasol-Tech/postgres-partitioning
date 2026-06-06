-- Range partitioning example (time-series events table).
-- Part of Postgres Partitioning by Viprasol Tech Private Limited (https://viprasol.com).

CREATE TABLE events (
    id      bigint GENERATED ALWAYS AS IDENTITY,
    ts      timestamptz NOT NULL,
    payload jsonb
) PARTITION BY RANGE (ts);

CREATE TABLE events_y2025m01 PARTITION OF events
    FOR VALUES FROM ('2025-01-01') TO ('2025-02-01');

CREATE TABLE events_y2025m02 PARTITION OF events
    FOR VALUES FROM ('2025-02-01') TO ('2025-03-01');

-- Default partition catches rows that fall outside defined ranges.
CREATE TABLE events_default PARTITION OF events DEFAULT;

-- Retention: drop the oldest month once it ages out.
DROP TABLE IF EXISTS events_y2025m01;

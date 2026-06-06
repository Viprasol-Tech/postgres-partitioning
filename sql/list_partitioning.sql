-- List partitioning example (sales by region).
-- Part of Postgres Partitioning by Viprasol Tech Private Limited (https://viprasol.com).

CREATE TABLE sales (
    id     bigint GENERATED ALWAYS AS IDENTITY,
    region text NOT NULL,
    amount numeric(12, 2) NOT NULL
) PARTITION BY LIST (region);

CREATE TABLE sales_emea PARTITION OF sales FOR VALUES IN ('DE', 'FR', 'GB');
CREATE TABLE sales_amer PARTITION OF sales FOR VALUES IN ('US', 'CA', 'BR');
CREATE TABLE sales_apac PARTITION OF sales FOR VALUES IN ('IN', 'JP', 'AU');
CREATE TABLE sales_other PARTITION OF sales DEFAULT;

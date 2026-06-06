<p align="center"><img src="docs/assets/logo.png" width="120"></p>

# Postgres Partitioning

### Range, list & hash partitioning DDL generators + a partition manager with time rollover and retention — tested fully offline.

*Built and maintained by [Viprasol Tech](https://viprasol.com) — Fintech Experts. Full-Stack Builders.*

![CI](https://img.shields.io/github/actions/workflow/status/Viprasol-Tech/postgres-partitioning/ci.yml?branch=main&style=flat-square)
![License: MIT](https://img.shields.io/badge/license-MIT-green?style=flat-square)
![Python](https://img.shields.io/badge/python-3.11%2B-blue?style=flat-square)
![Ruff](https://img.shields.io/badge/lint-ruff-261230?style=flat-square)
![Telegram](https://img.shields.io/badge/Telegram-viprasol__help-26A5E4?style=flat-square&logo=telegram)
![Stars](https://img.shields.io/github/stars/Viprasol-Tech/postgres-partitioning?style=flat-square)

A lightweight, dependency-free toolkit for designing and operating PostgreSQL declarative partitions. Generate correct DDL, manage the partition lifecycle, and validate everything without a database.

## ✨ Features

- 🧩 **Range, list & hash** partition DDL generators
- 🏗️ **Parent table builders** for every partitioning strategy
- 📅 **Monthly rollover** with deterministic, sortable partition names
- 🧹 **Retention** that picks exactly the partitions that have aged out
- 🔗 **Attach / detach / drop** lifecycle helpers (incl. `CONCURRENTLY`)
- 🛡️ **Safe quoting** of identifiers and literals to avoid injection
- 🔌 **Lazy psycopg** — apply DDL to a live DB, or stay fully offline
- 📜 **Ready-to-run SQL** examples in [`sql/`](sql/)
- ✅ **31 offline tests**, strict mypy, ruff-clean
- 🪶 **Zero runtime dependencies**

## 🚀 Quickstart

```bash
pip install -e ".[dev]"
python -m pytest
PYTHONPATH=src python examples/demo.py
```

## 🧑‍💻 Usage

```python
from datetime import date
from pg_partitioning import PartitionManager, PartitionSpec
from pg_partitioning.rollover import monthly_ranges

spec = PartitionSpec(
    table="events",
    columns_sql="id bigint, ts timestamptz NOT NULL, payload jsonb",
    partition_by=["ts"],
    strategy="range",
)
mgr = PartitionManager(spec=spec)

print(mgr.create_parent_ddl())

# Pre-create six months of partitions.
for stmt in mgr.monthly_rollover_ddl(start_year=2025, start_month=1, count=6):
    print(stmt)

# Drop anything older than the 3-month retention window.
ranges = monthly_ranges("events", 2025, 1, 6)
for stmt in mgr.retention_drop_ddl(ranges, today=date(2025, 6, 15), keep_months=3):
    print(stmt)
```

Pass a psycopg connection (`PartitionManager(spec=spec, conn=conn)`) and call
`mgr.apply(stmts)` to execute the generated DDL against a real database.

## 🗺️ Roadmap

- [x] Range / list / hash DDL generators
- [x] Monthly rollover + retention
- [x] Offline test suite
- [ ] Sub-partitioning helpers
- [ ] `pg_partman`-style background maintenance job
- [ ] CLI entry point

## 🤝 Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) and our
[Code of Conduct](CODE_OF_CONDUCT.md) before opening a PR.

## 📬 Contact — Viprasol Tech Private Limited

- 🌐 Website: [viprasol.com](https://viprasol.com)
- ✉️ Email: [support@viprasol.com](mailto:support@viprasol.com)
- 💬 Telegram: [t.me/viprasol_help](https://t.me/viprasol_help) · 📱 WhatsApp: +91 96336 52112
- 🐙 GitHub: [@Viprasol-Tech](https://github.com/Viprasol-Tech) · 💼 [LinkedIn](https://www.linkedin.com/in/viprasol/) · 𝕏 [@viprasol](https://twitter.com/viprasol)

> *Viprasol Tech — fintech software, algorithmic trading systems, MT4/MT5 bots, AI voice agents, and B2B SaaS. Need a custom build? [Get in touch](mailto:support@viprasol.com).*

## 📄 License

MIT © 2025 Viprasol Tech Private Limited — see [LICENSE](LICENSE).

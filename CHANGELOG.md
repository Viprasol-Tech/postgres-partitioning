# Changelog

All notable changes to this project are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2025-01-01

### Added

- Range, list, and hash partitioned-table DDL generators.
- Range / list / hash child partition generators.
- `PartitionManager` with create / attach / detach / drop helpers.
- Monthly rollover with deterministic partition names and bounds.
- Retention selection that drops partitions older than a keep window.
- Safe identifier and literal quoting helpers.
- Lazy psycopg execution via `PartitionManager.apply`.
- Ready-to-run SQL examples in `sql/`.
- Offline test suite, strict mypy config, ruff lint/format, CI, and Docker.

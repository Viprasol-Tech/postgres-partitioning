# Contributing

Thanks for your interest in improving Postgres Partitioning!

## Development setup

```bash
pip install -e ".[dev]"
```

## Before you open a PR

Run the full local gate — all four must pass:

```bash
python -m ruff check .
python -m ruff format --check .
python -m mypy src
python -m pytest
```

## Guidelines

- Keep the toolkit runnable fully offline — no test may require a live database.
- Add tests for any new DDL shape or manager behavior.
- Match the existing style (ruff + ruff format, strict mypy).
- Keep public functions documented with Google-style docstrings.

## Reporting issues

Use the issue templates under [`.github/ISSUE_TEMPLATE`](.github/ISSUE_TEMPLATE).
For security reports, see [SECURITY.md](SECURITY.md).

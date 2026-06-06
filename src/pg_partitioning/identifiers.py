"""SQL identifier and literal quoting helpers.

Part of Postgres Partitioning by Viprasol Tech Private Limited (https://viprasol.com).
"""

from __future__ import annotations

import re

_VALID_UNQUOTED = re.compile(r"^[a-z_][a-z0-9_]*$")


def quote_identifier(name: str) -> str:
    """Safely quote a SQL identifier (table/column name).

    Always double-quotes to preserve case and reject injection. Embedded
    double quotes are escaped by doubling, matching Postgres rules.

    Args:
        name: Raw identifier. May include a schema, e.g. ``public.events``.

    Returns:
        A quoted identifier safe to embed in DDL.

    Raises:
        ValueError: If ``name`` is empty.
    """
    if not name:
        raise ValueError("identifier must be non-empty")
    parts = name.split(".")
    quoted = [f'"{part.replace(chr(34), chr(34) * 2)}"' for part in parts]
    return ".".join(quoted)


def quote_literal(value: str) -> str:
    """Quote a string literal for embedding in DDL bound expressions.

    Args:
        value: Raw string value.

    Returns:
        A single-quoted SQL literal with embedded quotes doubled.
    """
    escaped = value.replace("'", "''")
    return f"'{escaped}'"


def needs_quoting(name: str) -> bool:
    """Return ``True`` if ``name`` would require quoting to be valid."""
    return _VALID_UNQUOTED.match(name) is None

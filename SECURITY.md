# Security Policy

## Supported versions

The latest released version on the `main` branch receives security fixes.

## Reporting a vulnerability

Please **do not** open a public issue for security problems.

Email **support@viprasol.com** with details and reproduction steps. We aim to
acknowledge reports within 3 business days and to provide a remediation timeline
after triage.

## Scope

This toolkit generates SQL strings. Identifiers and literals are quoted via the
helpers in `pg_partitioning.identifiers`, but callers are responsible for
validating any raw SQL fragments (e.g. `columns_sql`, bound expressions) they
pass in. Reports about unsafe handling of untrusted input are very welcome.

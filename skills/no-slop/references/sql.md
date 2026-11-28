# SQL

Linter: `sqlfluff lint --rules <below> --format json --disable-progress-bar --processes 1`. When a repo config (`.sqlfluff`, `setup.cfg`, `tox.ini`, or `pyproject.toml`) sets `dialect`, that config applies; otherwise the scanner passes `--dialect ansi --templater raw` and prints a note, since the default dialect is unset (https://docs.sqlfluff.com/en/stable/configuration/default_configuration.html). Exit 1 means hits or an unparsable file; a `PRS` or `TMP` violation marks the file not performed (https://docs.sqlfluff.com/en/stable/usage/cli). Not installed where this was written. Layout and capitalisation rules are left to the repo's formatter.

| Rule | Catches | Check | Source |
|---|---|---|---|
| AM01 | `DISTINCT` with `GROUP BY` | 6 | https://docs.sqlfluff.com/en/stable/reference/rules/ambiguous |
| AM04 | `SELECT *` | 2 | same |
| AM06 | mixed name and position references in GROUP or ORDER BY | 3 | same |
| AM07 | set branches with different column counts | 2 | same |
| AM08 | implicit cross join | 2 | same |
| AM09 | `LIMIT` without `ORDER BY` | 2 | same |
| ST01, ST04 | redundant `ELSE NULL`; nested CASE that flattens | 6 | https://docs.sqlfluff.com/en/stable/reference/rules/structure |
| ST02 | CASE that is a `COALESCE` | 1 | same |
| ST03, ST11 | unused CTE; outer-joined table never referenced | 4 | same |
| ST10 | always-true or always-false expressions such as `WHERE 1=1` | 4 | same |
| AL05, AL09 | unused alias; `col AS col` | 4, 6 | https://docs.sqlfluff.com/en/stable/reference/rules/aliasing |
| CV02, CV12 | `IFNULL`/`NVL` instead of `COALESCE`; joins written in `WHERE` | 3 | https://docs.sqlfluff.com/en/stable/reference/rules/convention |
| CV05 | `= NULL`, which is never true | 2 | same |
| RF01 | references to objects not in FROM | 2 | https://docs.sqlfluff.com/en/stable/reference/rules/references |

## Judgment checks

1. `EXCEPTION WHEN OTHERS THEN NULL` in PL/pgSQL. It catches nearly every error, rolls back the block's changes while the function returns normally, and costs more than a plain block. https://www.postgresql.org/docs/current/plpgsql-control-structures.html
2. `ON CONFLICT DO NOTHING` with no target, where the caller cannot tell a skip from an insert. Ask whether the conflict is expected. https://www.postgresql.org/docs/current/sql-insert.html
3. An existence `SELECT` before an `INSERT` where a unique constraint and `ON CONFLICT` already say it. https://www.postgresql.org/docs/current/sql-insert.html
4. `IF EXISTS` or `IF NOT EXISTS` in migrations that hide drift between environments. No source was found for this; it is reviewer judgment only.

## Regex rules

Always: `step-comment`, `scaffold-name`, `coverage-ignore`, `placeholder-string`, `todo`, `sql/when-others`, `sql/do-nothing`.
Only when sqlfluff did not check the file: `sql/select-star`, `sql/eq-null`, `sql/where-true`.

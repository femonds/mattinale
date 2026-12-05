import os
import re
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import boto3
import sqlparse

from mattinale.data_api import RdsDataApi
from mattinale.ports import DataApi, DatabaseResuming

MIGRATIONS = Path(__file__).parent / "migrations"

_FILENAME = re.compile(r"^(\d+)_\w+\.sql$")


@dataclass(frozen=True)
class _Migration:
    version: int
    name: str
    path: Path


def migrate(
    api: DataApi,
    migrations_dir: Path = MIGRATIONS,
    *,
    sleep: Callable[[float], None] = time.sleep,
    attempts: int = 10,
    wait_seconds: float = 5.0,
) -> list[str]:
    """Apply all pending migrations and return their names."""
    for _ in range(attempts - 1):
        try:
            return _apply_pending(api, migrations_dir)
        except DatabaseResuming:
            sleep(wait_seconds)
    return _apply_pending(api, migrations_dir)


def _apply_pending(api: DataApi, migrations_dir: Path) -> list[str]:
    api.execute(
        "CREATE TABLE IF NOT EXISTS schema_migrations ("
        "version integer PRIMARY KEY, "
        "name text NOT NULL, "
        "applied_at timestamptz NOT NULL DEFAULT now())"
    )
    applied = {row[0] for row in api.execute("SELECT version FROM schema_migrations")}
    pending = [m for m in _migrations(migrations_dir) if m.version not in applied]
    for migration in pending:
        _apply(api, migration)
    return [m.name for m in pending]


def _migrations(migrations_dir: Path) -> list[_Migration]:
    migrations = sorted(
        (
            _Migration(int(match[1]), path.stem, path)
            for path in migrations_dir.glob("*.sql")
            if (match := _FILENAME.match(path.name))
        ),
        key=lambda m: m.version,
    )
    versions = [m.version for m in migrations]
    if len(versions) != len(set(versions)):
        raise ValueError(f"duplicate migration versions in {migrations_dir}")
    return migrations


def _apply(api: DataApi, migration: _Migration) -> None:
    transaction_id = api.begin()
    try:
        for statement in _statements(migration.path.read_text()):
            api.execute(statement, transaction_id=transaction_id)
        api.execute(
            "INSERT INTO schema_migrations (version, name) VALUES (:version, :name)",
            {"version": migration.version, "name": migration.name},
            transaction_id=transaction_id,
        )
    except Exception:
        api.rollback(transaction_id)
        raise
    api.commit(transaction_id)


def _statements(sql: str) -> list[str]:
    return [
        statement
        for statement in (s.strip() for s in sqlparse.split(sql))
        if sqlparse.format(statement, strip_comments=True).strip()
    ]


def main() -> None:
    api = RdsDataApi(
        boto3.client("rds-data"),
        cluster_arn=os.environ["DB_CLUSTER_ARN"],
        secret_arn=os.environ["DB_SECRET_ARN"],
        database=os.environ["DB_NAME"],
    )
    applied = migrate(api)
    print("\n".join(f"applied {name}" for name in applied) or "nothing to do")


if __name__ == "__main__":
    main()

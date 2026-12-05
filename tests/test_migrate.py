from pathlib import Path
from unittest.mock import Mock

import pytest

from mattinale.migrate import migrate
from mattinale.ports import DatabaseResuming


class FakeDataApi:
    def __init__(self, applied: tuple[int, ...] = (), fail_on: str | None = None):
        self.applied = set(applied)
        self.fail_on = fail_on
        self.resuming_calls = 0
        self.statements: list[str] = []
        self.rolled_back: list[str] = []
        self._pending: dict[str, list[int]] = {}
        self._transactions = 0

    def begin(self) -> str:
        self._transactions += 1
        transaction_id = f"tx-{self._transactions}"
        self._pending[transaction_id] = []
        return transaction_id

    def execute(self, sql, params=None, transaction_id=None):
        if self.resuming_calls:
            self.resuming_calls -= 1
            raise DatabaseResuming
        if self.fail_on and self.fail_on in sql:
            raise RuntimeError("syntax error")
        if sql.startswith("SELECT version FROM schema_migrations"):
            return [[version] for version in sorted(self.applied)]
        if sql.startswith("INSERT INTO schema_migrations"):
            self._pending[transaction_id].append(params["version"])
        elif not sql.startswith("CREATE TABLE IF NOT EXISTS schema_migrations"):
            self.statements.append(sql)
        return []

    def commit(self, transaction_id: str) -> None:
        self.applied.update(self._pending.pop(transaction_id))

    def rollback(self, transaction_id: str) -> None:
        self._pending.pop(transaction_id)
        self.rolled_back.append(transaction_id)


def write(directory: Path, **migrations: str) -> Path:
    for name, sql in migrations.items():
        (directory / f"{name}.sql").write_text(sql)
    return directory


def test_applies_only_new_migrations_in_numeric_order(tmp_path):
    migrations = write(
        tmp_path,
        **{
            "1_first": "CREATE TABLE first (id int);",
            "10_third": "CREATE TABLE third (id int);",
            "2_second": "CREATE TABLE second (id int);",
        },
    )
    api = FakeDataApi(applied=(1,))

    applied = migrate(api, migrations)

    assert applied == ["2_second", "10_third"]
    assert api.statements == [
        "CREATE TABLE second (id int);",
        "CREATE TABLE third (id int);",
    ]
    assert api.applied == {1, 2, 10}


def test_second_run_does_nothing(tmp_path):
    migrations = write(tmp_path, **{"1_first": "CREATE TABLE first (id int);"})
    api = FakeDataApi()
    migrate(api, migrations)
    api.statements.clear()

    assert migrate(api, migrations) == []
    assert api.statements == []


def test_failing_migration_is_rolled_back_and_not_recorded(tmp_path):
    migrations = write(
        tmp_path,
        **{
            "1_ok": "CREATE TABLE ok (id int);",
            "2_broken": "CREATE TABLE fine (id int); CREATE TABLE broken (;",
            "3_later": "CREATE TABLE later (id int);",
        },
    )
    api = FakeDataApi(fail_on="broken")

    with pytest.raises(RuntimeError):
        migrate(api, migrations)

    assert api.applied == {1}
    assert api.rolled_back == ["tx-2"]
    assert "CREATE TABLE later (id int);" not in api.statements


def test_splits_files_with_dollar_quoted_blocks(tmp_path):
    function = (
        "CREATE FUNCTION touch() RETURNS trigger AS $$\n"
        "BEGIN\n"
        "  NEW.updated_at = now();\n"
        "  RETURN NEW;\n"
        "END;\n"
        "$$ LANGUAGE plpgsql;"
    )
    migrations = write(
        tmp_path,
        **{
            "1_function": f"-- touch rows\n{function}\n\n"
            "CREATE TABLE item (id int);\n-- trailing comment\n"
        },
    )
    api = FakeDataApi()

    migrate(api, migrations)

    assert api.statements == [
        f"-- touch rows\n{function}",
        "CREATE TABLE item (id int);",
    ]


def test_waits_and_retries_while_database_resumes(tmp_path):
    migrations = write(tmp_path, **{"1_first": "CREATE TABLE first (id int);"})
    api = FakeDataApi()
    api.resuming_calls = 2
    sleep = Mock()

    assert migrate(api, migrations, sleep=sleep) == ["1_first"]
    assert sleep.call_count == 2


def test_gives_up_when_database_keeps_resuming(tmp_path):
    migrations = write(tmp_path, **{"1_first": "CREATE TABLE first (id int);"})
    api = FakeDataApi()
    api.resuming_calls = 100

    with pytest.raises(DatabaseResuming):
        migrate(api, migrations, sleep=Mock())


def test_rejects_duplicate_versions(tmp_path):
    migrations = write(tmp_path, **{"1_a": "SELECT 1;", "01_b": "SELECT 2;"})

    with pytest.raises(ValueError, match="duplicate"):
        migrate(FakeDataApi(), migrations)


def test_ships_the_newsletter_issue_migration():
    api = FakeDataApi()

    assert migrate(api) == ["0001_newsletter_issue"]
    assert any("CREATE TABLE newsletter_issue" in s for s in api.statements)

from collections.abc import Callable
from typing import Any

from mattinale.ports import DatabaseResuming, SqlValue


class RdsDataApi:
    def __init__(
        self, client: Any, *, cluster_arn: str, secret_arn: str, database: str
    ):
        self._client = client
        self._target = {"resourceArn": cluster_arn, "secretArn": secret_arn}
        self._database = database

    def execute(
        self,
        sql: str,
        params: dict[str, int | str] | None = None,
        transaction_id: str | None = None,
    ) -> list[list[SqlValue]]:
        request: dict[str, Any] = {"database": self._database, "sql": sql}
        if params:
            request["parameters"] = [
                _parameter(name, value) for name, value in params.items()
            ]
        if transaction_id:
            request["transactionId"] = transaction_id
        response = self._call(self._client.execute_statement, **request)
        return [
            [_value(field) for field in record]
            for record in response.get("records", [])
        ]

    def begin(self) -> str:
        response = self._call(self._client.begin_transaction, database=self._database)
        return response["transactionId"]

    def commit(self, transaction_id: str) -> None:
        self._call(self._client.commit_transaction, transactionId=transaction_id)

    def rollback(self, transaction_id: str) -> None:
        self._call(self._client.rollback_transaction, transactionId=transaction_id)

    def _call(self, operation: Callable[..., dict], **request: Any) -> dict:
        try:
            return operation(**self._target, **request)
        except self._client.exceptions.DatabaseResumingException as error:
            raise DatabaseResuming from error


def _parameter(name: str, value: int | str) -> dict:
    kind = "longValue" if isinstance(value, int) else "stringValue"
    return {"name": name, "value": {kind: value}}


def _value(field: dict) -> SqlValue:
    if field.get("isNull"):
        return None
    return next(iter(field.values()))

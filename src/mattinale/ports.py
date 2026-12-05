from datetime import datetime
from typing import Protocol

from mattinale.model import NewsletterIssue


class Summarizer(Protocol):
    def summarize(self, sender: str, subject: str, text: str, links: list[str]) -> str:
        """Return the raw JSON answer; links are referenced by 1-based position."""


class NewsletterStore(Protocol):
    def add(self, issue: NewsletterIssue) -> None: ...

    def unsent(self) -> list[NewsletterIssue]: ...

    def mark_digest_sent(self, raw_s3_keys: list[str], sent_at: datetime) -> None: ...


class MailSender(Protocol):
    def send(self, subject: str, html: str, text: str) -> None: ...


class DatabaseResuming(Exception):
    """The paused database is waking up; the call can be retried shortly."""


type SqlValue = int | str | None


class DataApi(Protocol):
    def execute(
        self,
        sql: str,
        params: dict[str, int | str] | None = None,
        transaction_id: str | None = None,
    ) -> list[list[SqlValue]]: ...

    def begin(self) -> str: ...

    def commit(self, transaction_id: str) -> None: ...

    def rollback(self, transaction_id: str) -> None: ...

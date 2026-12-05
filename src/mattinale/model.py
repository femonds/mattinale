from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel

Status = Literal["summarized", "unknown_sender", "failed"]


class KeyInsight(BaseModel):
    text: str
    url: str | None


class Summary(BaseModel):
    title: str
    summary: str
    key_insights: list[KeyInsight]


@dataclass(frozen=True)
class NewsletterIssue:
    raw_s3_key: str
    sender: str
    subject: str
    web_url: str | None
    body_text: str
    status: Status
    summary: Summary

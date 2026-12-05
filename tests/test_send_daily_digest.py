from datetime import UTC, datetime
from unittest.mock import Mock

import pytest

from mattinale.alba.send_daily_digest import send_daily_digest
from mattinale.model import KeyInsight, NewsletterIssue, Summary

NOW = datetime(2026, 11, 3, 6, 0, tzinfo=UTC)


def issue(
    raw_s3_key: str = "inbound/issue-42",
    *,
    status: str = "summarized",
    web_url: str | None = "https://cloudweekly.example/issues/42",
    title: str = "Serverlose Datenbanken",
) -> NewsletterIssue:
    return NewsletterIssue(
        raw_s3_key=raw_s3_key,
        sender="news@cloudweekly.example",
        subject="Cloud Weekly #42: Serverless databases",
        web_url=web_url,
        body_text="Aurora can pause when idle.",
        status=status,
        summary=Summary(
            title=title,
            summary="Cloud Weekly stellt Datenbanken vor, die auf null skalieren.",
            key_insights=[
                KeyInsight(
                    text="Aurora pausiert im Leerlauf.",
                    url="https://cloudweekly.example/articles/aurora-scale-to-zero",
                ),
                KeyInsight(text="Kaltstarts kosten etwa 15 Sekunden.", url=None),
            ],
        ),
    )


def store_with(*issues: NewsletterIssue) -> Mock:
    store = Mock()
    store.unsent.return_value = list(issues)
    return store


def sent_mail(mail_sender: Mock) -> tuple[str, str, str]:
    mail_sender.send.assert_called_once()
    return mail_sender.send.call_args.args


@pytest.mark.parametrize(
    ("now", "expected_date"),
    [
        (datetime(2026, 3, 28, 23, 30, tzinfo=UTC), "29.03.2026"),
        (datetime(2026, 6, 30, 22, 30, tzinfo=UTC), "01.07.2026"),
        (datetime(2026, 10, 24, 22, 30, tzinfo=UTC), "25.10.2026"),
        (datetime(2026, 10, 25, 22, 30, tzinfo=UTC), "25.10.2026"),
    ],
)
def test_subject_carries_berlin_date_across_dst_changes(now, expected_date):
    mail_sender = Mock()

    send_daily_digest(now, store=store_with(issue()), mail_sender=mail_sender)

    subject, _, _ = sent_mail(mail_sender)
    assert subject == f"News Übersicht {expected_date} (1)"


def test_subject_counts_only_summarized_issues():
    mail_sender = Mock()
    store = store_with(
        issue("inbound/a"),
        issue("inbound/b", status="unknown_sender"),
        issue("inbound/c", status="failed"),
        issue("inbound/d"),
    )

    send_daily_digest(NOW, store=store, mail_sender=mail_sender)

    subject, _, _ = sent_mail(mail_sender)
    assert subject == "News Übersicht 03.11.2026 (2)"


def test_html_section_links_title_and_key_insights():
    mail_sender = Mock()

    send_daily_digest(NOW, store=store_with(issue()), mail_sender=mail_sender)

    _, html, _ = sent_mail(mail_sender)
    assert 'href="https://cloudweekly.example/issues/42"' in html
    assert "Serverlose Datenbanken</a>" in html
    assert "Cloud Weekly stellt Datenbanken vor" in html
    assert 'href="https://cloudweekly.example/articles/aurora-scale-to-zero"' in html
    assert "Aurora pausiert im Leerlauf.</a>" in html
    assert "Kaltstarts kosten etwa 15 Sekunden." in html


def test_html_title_without_web_url_is_not_linked():
    mail_sender = Mock()

    send_daily_digest(
        NOW, store=store_with(issue(web_url=None)), mail_sender=mail_sender
    )

    _, html, _ = sent_mail(mail_sender)
    assert "Serverlose Datenbanken</a>" not in html
    assert "Serverlose Datenbanken" in html


def test_html_escapes_newsletter_content():
    mail_sender = Mock()

    send_daily_digest(
        NOW,
        store=store_with(issue(title="<script>alert(1)</script>")),
        mail_sender=mail_sender,
    )

    _, html, _ = sent_mail(mail_sender)
    assert "<script>" not in html
    assert "&lt;script&gt;" in html


def test_plaintext_carries_the_same_content_with_urls():
    mail_sender = Mock()

    send_daily_digest(NOW, store=store_with(issue()), mail_sender=mail_sender)

    _, _, text = sent_mail(mail_sender)
    assert "Serverlose Datenbanken" in text
    assert "https://cloudweekly.example/issues/42" in text
    assert "Cloud Weekly stellt Datenbanken vor" in text
    assert "Aurora pausiert im Leerlauf." in text
    assert "https://cloudweekly.example/articles/aurora-scale-to-zero" in text
    assert "Kaltstarts kosten etwa 15 Sekunden." in text
    assert "<" not in text


def test_day_without_summarized_issues_sends_friendly_empty_mail():
    mail_sender = Mock()
    store = store_with()

    send_daily_digest(NOW, store=store, mail_sender=mail_sender)

    subject, html, text = sent_mail(mail_sender)
    assert subject == "News Übersicht 03.11.2026 (0)"
    for body in (html, text):
        assert "Heute sind keine Newsletter eingegangen. Hab einen schönen Tag!" in body
    store.mark_digest_sent.assert_not_called()


def test_exactly_the_included_issues_are_marked_as_sent():
    store = store_with(
        issue("inbound/a"),
        issue("inbound/b", status="unknown_sender"),
        issue("inbound/c"),
    )

    send_daily_digest(NOW, store=store, mail_sender=Mock())

    store.mark_digest_sent.assert_called_once_with(["inbound/a", "inbound/c"], NOW)


def test_failed_send_marks_nothing_as_sent():
    store = store_with(issue())
    mail_sender = Mock()
    mail_sender.send.side_effect = RuntimeError("SES unavailable")

    with pytest.raises(RuntimeError):
        send_daily_digest(NOW, store=store, mail_sender=mail_sender)

    store.mark_digest_sent.assert_not_called()

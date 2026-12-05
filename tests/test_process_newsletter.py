import json
from pathlib import Path
from unittest.mock import Mock

import pytest
from pydantic import ValidationError

from mattinale.postino.process_newsletter import process_newsletter

FIXTURES = Path(__file__).parent / "fixtures"
RAW_S3_KEY = "inbound/issue-42"


def summarizer_answering(answer: dict) -> Mock:
    summarizer = Mock()
    summarizer.summarize.return_value = json.dumps(answer)
    return summarizer


def stored_entry(store: Mock):
    store.add.assert_called_once()
    return store.add.call_args.args[0]


def test_html_newsletter_is_stored_as_summarized_entry():
    summarizer = summarizer_answering(
        {
            "title": "Serverlose Datenbanken",
            "summary": "Cloud Weekly stellt Datenbanken vor, die auf null skalieren.",
            "key_insights": [
                {"text": "Aurora pausiert im Leerlauf.", "link": 1},
                {"text": "Die Data API macht VPC-Anbindung überflüssig.", "link": 2},
                {"text": "Kaltstarts kosten etwa 15 Sekunden.", "link": 3},
            ],
        }
    )
    store = Mock()

    process_newsletter(
        (FIXTURES / "simple_html.eml").read_bytes(),
        RAW_S3_KEY,
        summarizer=summarizer,
        store=store,
    )

    entry = stored_entry(store)
    assert entry.raw_s3_key == RAW_S3_KEY
    assert entry.sender == "news@cloudweekly.example"
    assert entry.subject == "Cloud Weekly #42: Serverless databases"
    assert entry.status == "summarized"
    assert entry.summary.title == "Serverlose Datenbanken"
    assert entry.summary.summary == (
        "Cloud Weekly stellt Datenbanken vor, die auf null skalieren."
    )
    assert [(i.text, i.url) for i in entry.summary.key_insights] == [
        (
            "Aurora pausiert im Leerlauf.",
            "https://cloudweekly.example/articles/aurora-scale-to-zero",
        ),
        (
            "Die Data API macht VPC-Anbindung überflüssig.",
            "https://cloudweekly.example/articles/data-api",
        ),
        (
            "Kaltstarts kosten etwa 15 Sekunden.",
            "https://cloudweekly.example/articles/cold-starts",
        ),
    ]


def test_link_index_outside_the_link_list_becomes_none():
    summarizer = summarizer_answering(
        {
            "title": "Serverlose Datenbanken",
            "summary": "Kurzfassung.",
            "key_insights": [
                {"text": "Erfundener Link.", "link": 99},
                {"text": "Index null gibt es nicht.", "link": 0},
                {"text": "Ohne Link.", "link": None},
            ],
        }
    )
    store = Mock()

    process_newsletter(
        (FIXTURES / "simple_html.eml").read_bytes(),
        RAW_S3_KEY,
        summarizer=summarizer,
        store=store,
    )

    entry = stored_entry(store)
    assert entry.status == "summarized"
    assert [i.url for i in entry.summary.key_insights] == [None, None, None]


@pytest.mark.parametrize(
    "answer",
    [
        {"title": "Ohne Zusammenfassung", "key_insights": []},
        {
            "title": "Zu wenige Key Insights",
            "summary": "Kurzfassung.",
            "key_insights": [{"text": "Nur einer.", "link": 1}],
        },
    ],
)
def test_structurally_invalid_answer_fails_without_storing(answer):
    store = Mock()

    with pytest.raises(ValidationError):
        process_newsletter(
            (FIXTURES / "simple_html.eml").read_bytes(),
            RAW_S3_KEY,
            summarizer=summarizer_answering(answer),
            store=store,
        )

    store.add.assert_not_called()


def test_summarizer_gets_readable_text_and_links_in_order():
    summarizer = summarizer_answering(
        {
            "title": "Titel",
            "summary": "Kurzfassung.",
            "key_insights": [{"text": f"Insight {n}.", "link": n} for n in (1, 2, 3)],
        }
    )

    process_newsletter(
        (FIXTURES / "simple_html.eml").read_bytes(),
        RAW_S3_KEY,
        summarizer=summarizer,
        store=Mock(),
    )

    sender, subject, text, links = summarizer.summarize.call_args.args
    assert sender == "news@cloudweekly.example"
    assert subject == "Cloud Weekly #42: Serverless databases"
    assert "Aurora can pause when idle" in text
    assert "<" not in text
    assert "font-family" not in text
    assert links == [
        "https://cloudweekly.example/articles/aurora-scale-to-zero",
        "https://cloudweekly.example/articles/data-api",
        "https://cloudweekly.example/articles/cold-starts",
    ]

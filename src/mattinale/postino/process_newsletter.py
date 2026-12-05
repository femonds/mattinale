from email import message_from_bytes, policy
from email.message import EmailMessage
from email.utils import parseaddr

from bs4 import BeautifulSoup

from mattinale.barista.summary import parse_summary
from mattinale.model import NewsletterIssue
from mattinale.ports import NewsletterStore, Summarizer


def process_newsletter(
    raw_mail: bytes,
    raw_s3_key: str,
    *,
    summarizer: Summarizer,
    store: NewsletterStore,
) -> None:
    message: EmailMessage = message_from_bytes(raw_mail, policy=policy.default)
    sender = parseaddr(message["From"])[1]
    subject = message["Subject"]
    text, links = _extract(message)

    raw_answer = summarizer.summarize(sender, subject, text, links)

    store.add(
        NewsletterIssue(
            raw_s3_key=raw_s3_key,
            sender=sender,
            subject=subject,
            web_url=None,
            body_text=text,
            status="summarized",
            summary=parse_summary(raw_answer, links),
        )
    )


def _extract(message: EmailMessage) -> tuple[str, list[str]]:
    html = message.get_body(preferencelist=("html",)).get_content()
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["style", "script"]):
        tag.decompose()
    links = list(dict.fromkeys(a["href"] for a in soup.find_all("a", href=True)))
    return soup.get_text("\n", strip=True), links

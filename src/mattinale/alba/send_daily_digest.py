from datetime import datetime
from zoneinfo import ZoneInfo

from jinja2 import Environment, PackageLoader

from mattinale.ports import MailSender, NewsletterStore

_BERLIN = ZoneInfo("Europe/Berlin")
_HTML = Environment(loader=PackageLoader("mattinale.alba"), autoescape=True)
_TEXT = Environment(loader=PackageLoader("mattinale.alba"), autoescape=False)


def send_daily_digest(
    now: datetime, *, store: NewsletterStore, mail_sender: MailSender
) -> None:
    issues = [i for i in store.unsent() if i.status == "summarized"]
    date = now.astimezone(_BERLIN).strftime("%d.%m.%Y")

    mail_sender.send(
        f"News Übersicht {date} ({len(issues)})",
        _HTML.get_template("digest.html").render(issues=issues),
        _TEXT.get_template("digest.txt").render(issues=issues),
    )

    if issues:
        store.mark_digest_sent([i.raw_s3_key for i in issues], now)

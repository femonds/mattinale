from pydantic import BaseModel, Field

from mattinale.model import KeyInsight, Summary


class _AnswerInsight(BaseModel):
    text: str
    link: int | None


class _Answer(BaseModel):
    title: str
    summary: str
    key_insights: list[_AnswerInsight] = Field(min_length=3, max_length=5)


def parse_summary(raw_answer: str, links: list[str]) -> Summary:
    """Validate the raw LLM answer; links are referenced by 1-based position."""
    answer = _Answer.model_validate_json(raw_answer)
    return Summary(
        title=answer.title,
        summary=answer.summary,
        key_insights=[
            KeyInsight(text=i.text, url=_resolve(i.link, links))
            for i in answer.key_insights
        ],
    )


def _resolve(link: int | None, links: list[str]) -> str | None:
    if link is None or not 1 <= link <= len(links):
        return None
    return links[link - 1]

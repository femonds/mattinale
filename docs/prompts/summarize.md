# Prompt: summarize

The summarization prompt is versioned with the code. This page only points to it.

| Version | File | Used since |
|---|---|---|
| `summarize_v1` | [`src/mattinale/barista/prompts/summarize_v1.md`](../../src/mattinale/barista/prompts/summarize_v1.md) | 0.1.0 |

## Contract

The answer is validated with pydantic in `src/mattinale/barista/summary.py`:

* `title`: string
* `summary`: string
* `key_insights`: 3 to 5 entries of `text` (string) and `link` (1-based index into the link list, or null)

A `link` that is not in the list becomes null. A structurally invalid answer raises and triggers a retry.

## Changing the prompt

Never edit a released version. Add `summarize_v2.md` next to it and add a row to the table above.

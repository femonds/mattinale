# ADR-0003: Use Mistral as the LLM for summaries

* **Status**: Accepted
* **Date**: 2026-10-23
* **Deciders**: Felix Emonds

## Context

Every incoming newsletter is summarized into a German title, one or two paragraphs and 3 to 5 key insights with links. This needs a hosted LLM that can answer in structured JSON. Volume is a handful of newsletters per day, so cost per call matters less than predictability and an existing account. The operator already pays for a Mistral subscription and prefers EU providers in principle.

## Decision

We will use the Mistral API through the official `mistralai` Python SDK in JSON mode, with the current Mistral Small model pinned to a fixed version identifier (never `-latest`). The prompt is versioned with the code (`summarize_v1`), and the answer is validated with pydantic.

## Considered Alternatives

### Option A: OpenAI
* Pro: very mature structured-output support
* Con: no existing account, US provider

### Option B: Anthropic Claude (direct or via Bedrock)
* Pro: strong summarization quality, Bedrock keeps traffic inside AWS
* Con: no existing subscription, additional cost

### Option C: Mistral (picked)
* Pro: existing subscription, EU provider, JSON mode, small models are cheap and sufficient for summaries
* Con: one more external dependency outside AWS, API key has to be managed as a secret
* Tipping factor: the subscription already exists

## Consequences

* **Positive**: no new vendor or contract, low cost per newsletter.
* **Negative**: the Mistral API key is a secret that lives outside AWS IAM. It is stored as an SSM SecureString created out-of-band, so it never enters Terraform code or state.
* **Neutral**: the summarizer is a port of the application core, so swapping the provider later only means a new adapter.

## References

* Spec: https://codeberg.org/Tr3mo89/rss-feed-ai/issues/47
* Prompt reference: `docs/prompts/summarize.md`

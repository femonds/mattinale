# ADR-0004: Use Python for the Lambda functions

* **Status**: Accepted
* **Date**: 2026-10-23
* **Deciders**: Felix Emonds

## Context

The application consists of two Lambda functions (`process` and `digest`) that parse MIME mails, extract text and links from HTML, call an LLM and talk to Aurora through the RDS Data API. The operator maintains the code alone and works mostly in Python. The infrastructure is written in Terraform, so the Lambda language is independent of the IaC tooling.

## Decision

We will write all application code in Python 3.13. Dependencies and the lockfile are managed with `uv`, tests run with `pytest`, linting and formatting with `ruff`. The project lives at the repository root (`pyproject.toml`, `src/newsletter_digest/`, `tests/`).

## Considered Alternatives

### Option A: TypeScript
* Pro: matches the operator's AWS CDK experience
* Con: weaker standard library for MIME parsing, CDK is not used here

### Option B: Go
* Pro: fast cold starts, single binary
* Con: not the operator's main language, more code for HTML and JSON handling

### Option C: Python (picked)
* Pro: operator's main language, `email` in the standard library, mature libraries (`beautifulsoup4`, `pydantic`, `mistralai`, `boto3` in the runtime)
* Con: slower cold starts than Go, dependencies must be bundled into the zip
* Tipping factor: operator expertise and the library ecosystem

## Consequences

* **Positive**: one language for application code and the migration runner, short feedback loop with `uv run pytest`.
* **Negative**: the Lambda zip has to include the third-party dependencies, so the build step has to be wired into Terraform.
* **Neutral**: Python 3.13 instead of the newest release, because it is a stable Lambda runtime. `lambda.tf` still says `python3.12` and is updated in the infrastructure ticket.

## References

* Spec: https://codeberg.org/Tr3mo89/rss-feed-ai/issues/47
* Ticket: https://codeberg.org/Tr3mo89/rss-feed-ai/issues/50

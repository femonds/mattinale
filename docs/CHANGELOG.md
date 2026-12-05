# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html)
where applicable.

## [Unreleased]

### Added
* Migrations runner (`python -m mattinale.migrate`): applies numbered SQL migrations over the RDS Data API, one transaction per migration, tracked in `schema_migrations`, retries while a paused Aurora cluster resumes
* Migration `0001_newsletter_issue` with a unique `raw_s3_key` and a generated `simple` `tsvector` column with GIN index
* CI logic in `scripts/ci/`, the workflows only call the scripts (ADR-0008)
* semgrep and shellcheck as pre-commit hooks
* Initial Terraform/Terragrunt setup for AWS (Lambda, Aurora Serverless v2, SES, EventBridge Scheduler)
* Codeberg CI (Woodpecker) pipeline: `fmt`/`tflint`/`checkov`/`gitleaks`/`ruff` validation and `terragrunt plan` on every push and PR, `terragrunt apply` gated behind a manual trigger on `main`
* Python project with uv, pytest and ruff at the repo root
* Use case *process newsletter*: parses an HTML newsletter, extracts text and links, summarizes it through the summarizer port and stores a `summarized` entry; unknown link indices become null
* Use case *send daily digest*: renders all unsent `summarized` entries as a multipart mail (HTML and plaintext) with the subject „News Übersicht TT.MM.JJJJ (n)" in Europe/Berlin, sends a friendly empty mail on days without newsletters and marks only successfully sent entries
* Versioned prompt `summarize_v1` and its reference in `docs/prompts/summarize.md`
* ADR-0003 (Mistral as LLM) and ADR-0004 (Python for Lambda)
* ADR-0006 (Mistral API key in Secrets Manager)
* Auto-generated module documentation via `terraform-docs` (`modules/mattinale/README.md`), checked for staleness in CI
* GitHub Actions CI (pre-commit hooks, full-history gitleaks scan, pytest, `terragrunt plan`) and a manual deploy workflow gated by the `prod` environment (ADR-0007)
* Pre-commit configuration as the single source of truth for static checks (gitleaks, ruff, uv-lock, tofu/terragrunt fmt, tflint, terraform-docs, checkov, zizmor)
* Module `github-oidc` and unit `live/bootstrap/github-oidc` for GitHub OIDC roles
* Runbook for setting up the GitHub repository
* Dependabot for GitHub Actions and uv
* `.opentofu-version` and `.terragrunt-version` pin the tool versions locally and in CI

### Changed
* Repository moved from Codeberg to GitHub
* Digest templates share one Jinja environment that autoescapes HTML only
* Project renamed to Mattinale: Python package `mattinale` with the subpackages `postino` (receive), `barista` (summarize) and `alba` (digest), Terraform module `modules/mattinale`, Terragrunt unit `live/prod/mattinale`, resource prefix and state bucket prefix `mattinale`
* Mistral API key moved from an SSM SecureString to a Secrets Manager secret `mattinale/mistral-api-key`, created empty by Terraform
* Daily digest moved from 07:00 to 06:30 Europe/Berlin
* Sender and recipient emails are read from environment variables instead of `terragrunt.hcl` and are marked sensitive

### Deprecated
* (nothing yet)

### Removed
* Composite action `setup-terragrunt`, replaced by `scripts/ci/install-terragrunt.sh`
* Superseded Hetzner/n8n design docs
* Woodpecker pipelines (`.woodpecker/`), replaced by GitHub Actions
* Unused `aws_region` variable of the `mattinale` module

### Fixed
* (nothing yet)

### Security
* CI authenticates to AWS via OIDC with short-lived credentials instead of static access keys
* Actions and pre-commit hooks pinned to commit SHAs
* Existing checkov findings recorded in `modules/.checkov.baseline`, new findings fail the build

---

## How to maintain this file

* Newest entries at the top, under `[Unreleased]`
* When you cut a release (or hit a meaningful milestone), move entries under a versioned heading like `## [0.1.0] - 2026-07-15`
* Use the six headings (Added, Changed, Deprecated, Removed, Fixed, Security) consistently
* Keep entries short and human-readable. One bullet per change. Skip implementation detail.
* Link to issues/MRs/ADRs where relevant

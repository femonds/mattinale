# ADR-0008: Keep CI logic in scripts, pipelines only call them

* **Status**: Accepted
* **Date**: 2026-12-05
* **Deciders**: Felix Emonds

## Context

The project already moved its CI once, from Woodpecker to GitHub Actions (ADR-0007). Each move meant rewriting every pipeline step in a new syntax. Logic embedded in workflow YAML can also not be run locally the same way CI runs it.

## Decision

All CI/CD logic lives in shell scripts under `scripts/ci/`. A pipeline definition only does what is specific to its platform: triggers, permissions, tool installation, credentials (OIDC) and calling a script.

## Considered Alternatives

### Option A: Logic in the workflow YAML
* Pro: everything in one file
* Con: tied to one CI platform, not runnable locally

### Option B: A task runner such as `just` or `make`
* Pro: one entry point with named targets
* Con: one more tool to install locally and in every CI image

### Option C: Plain shell scripts (picked)
* Pro: run the same way locally and on any CI platform, no extra tool
* Con: shell needs care, mitigated by `set -euo pipefail` and shellcheck in pre-commit
* Tipping factor: switching to GitLab CI or another platform only means writing a new thin pipeline file

## Consequences

* **Positive**: a check that passes with `scripts/ci/checks.sh` locally also passes in CI; pipelines stay small.
* **Negative**: the scripts assume a Linux runner for tool installation (`install-terragrunt.sh`).
* **Neutral**: platform-specific setup (for example `setup-uv` or OIDC credentials) stays in the pipeline file.

## References

* ADR-0007: GitHub Actions with OIDC
* `scripts/ci/`

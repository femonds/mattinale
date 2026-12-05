#!/usr/bin/env bash
# Static checks: all pre-commit hooks plus a gitleaks scan of the full history.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"

uv run --frozen pre-commit run --all-files --show-diff-on-failure
uv run --frozen pre-commit run --hook-stage manual gitleaks-history

#!/usr/bin/env bash
# Usage: terragrunt.sh plan|apply [unit]
# Expects AWS credentials and the MATTINALE_* variables in the environment.
set -euo pipefail
action="${1:?usage: terragrunt.sh plan|apply [unit]}"
unit="${2:-live/prod/mattinale}"
cd "$(git rev-parse --show-toplevel)/$unit"

export TG_TF_PATH=tofu
export TG_NON_INTERACTIVE=true

case "$action" in
  # The plan role is read-only and cannot write the lock file.
  plan) terragrunt plan -input=false -lock=false ;;
  apply) terragrunt apply -input=false -auto-approve ;;
  *) echo "unknown action: $action" >&2; exit 2 ;;
esac

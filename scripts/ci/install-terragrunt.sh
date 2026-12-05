#!/usr/bin/env bash
# Installs the Terragrunt version pinned in .terragrunt-version (linux/amd64)
# after verifying its checksum.
set -euo pipefail
root="$(git rev-parse --show-toplevel)"
version="$(tr -d '[:space:]' < "$root/.terragrunt-version")"
base="https://github.com/gruntwork-io/terragrunt/releases/download/v${version}"
bin_dir="${1:?usage: install-terragrunt.sh <bin-dir>}"
mkdir -p "$bin_dir"

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
cd "$tmp"
curl -fsSLO "${base}/terragrunt_linux_amd64"
curl -fsSLO "${base}/SHA256SUMS"
grep ' terragrunt_linux_amd64$' SHA256SUMS | sha256sum --check --strict -
install -m 0755 terragrunt_linux_amd64 "$bin_dir/terragrunt"
"$bin_dir/terragrunt" --version

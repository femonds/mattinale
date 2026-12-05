# ADR-0007: Run CI/CD on GitHub Actions with OIDC

* **Status**: Accepted
* **Date**: 2026-11-23
* **Deciders**: Felix Emonds

## Context

The repository moves from Codeberg to a public GitHub repository. On Codeberg, Woodpecker pipelines ran the static checks, `terragrunt plan` and a manual `terragrunt apply`. Both AWS pipelines used static IAM access keys stored as repository secrets. Ticket 12 already asked for short-lived credentials instead.

A public repository adds constraints:

* Actions logs are public. Plan output must not reveal email addresses or the AWS account id.
* Anyone can open a pull request from a fork. Such runs must not reach AWS.
* Private configuration such as email addresses must not be committed.

The static checks were defined twice, once in the Woodpecker pipeline and once as local commands.

## Decision

We will run CI/CD on GitHub Actions and authenticate to AWS via GitHub OIDC:

* A read-only plan role can be assumed from pull requests and pushes to `main`. An apply role can only be assumed from jobs in the GitHub environment `prod`, which requires manual approval and only allows `main`. The OIDC provider and both roles are created by `live/bootstrap/github-oidc`, applied once locally.
* `.pre-commit-config.yaml` is the single source of truth for static checks. CI runs it with `--all-files`.
* Terragrunt reads private configuration with `get_env()`. The values come from `.envrc` locally and from GitHub repository secrets in CI. Sensitive Terraform variables and secret masking keep them out of public logs.
* Actions and pre-commit hooks are pinned to commit SHAs.

## Considered Alternatives

### Option A: Keep static access keys as GitHub secrets
* Pro: no bootstrap step
* Con: long-lived keys that can leak and have to be rotated by hand

### Option B: Private configuration in SSM Parameter Store
* Pro: one source for local and CI runs
* Con: needs AWS access before Terragrunt can even parse, and a manual step before the first apply

### Option C: GitHub Actions, OIDC, private values via environment variables (picked)
* Pro: no stored AWS credentials, apply can be traced to one approved run, standard mechanisms only
* Con: a one-time local bootstrap with admin credentials; private values have to be kept in two places (`.envrc` and GitHub secrets)
* Tipping factor: removes all long-lived CI credentials, which matters more in a public repository

## Consequences

* **Positive**: no access keys to leak or rotate; fork pull requests cannot reach AWS; a check that passes locally also passes in CI.
* **Negative**: the apply role can still create IAM roles with inline policies for the project. The environment approval is the control for that, not IAM alone. The plan runs with `-lock=false` because the read-only role cannot write the lock file.
* **Neutral**: existing checkov findings are recorded in `modules/.checkov.baseline`. New findings fail the build. The existing ones still need to be triaged.

## References

* `docs/runbook/github-repository-setup.md`
* GitHub Docs: [Configuring OpenID Connect in Amazon Web Services](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/configuring-openid-connect-in-amazon-web-services)

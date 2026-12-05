# Runbook: Set up the GitHub repository

* **When to use this**: once, after creating the GitHub repository, or when moving to a new AWS account.
* **Estimated time**: 30 minutes.
* **Prerequisites**: admin credentials for the AWS account (`aws sts get-caller-identity` succeeds), admin access to the GitHub repository, `tofu` and `terragrunt` in the versions from `.opentofu-version` and `.terragrunt-version`, a filled `.envrc` (see `.envrc.example`).
* **Risk level**: Medium. A wrong trust policy either blocks CI or lets the wrong workflows into AWS.

## Goal

GitHub Actions can run `terragrunt plan` on pull requests and `terragrunt apply` after approval, using short-lived OIDC credentials only. No AWS access key exists for CI.

## Procedure

### 1. Load the local configuration

```bash
source .envrc
echo "$MATTINALE_GITHUB_REPOSITORY"
```

Expected: `owner/name` of the GitHub repository.

### 2. Create the OIDC provider and the CI roles

```bash
cd live/bootstrap/github-oidc
terragrunt apply
```

Expected: `aws_iam_openid_connect_provider.github`, `aws_iam_role.plan` and `aws_iam_role.apply` are created. The outputs show `github-actions-mattinale-plan` and `github-actions-mattinale-apply`.

### 3. Add the repository secrets

Under **Settings → Secrets and variables → Actions → Repository secrets**:

| Secret | Value |
| --- | --- |
| `AWS_ACCOUNT_ID` | 12-digit AWS account id |
| `DIGEST_SENDER_EMAIL` | same as `MATTINALE_DIGEST_SENDER_EMAIL` |
| `DIGEST_RECIPIENT_EMAIL` | same as `MATTINALE_DIGEST_RECIPIENT_EMAIL` |

Use secrets, not variables: GitHub only masks secrets in logs.

### 4. Create the `prod` environment

Under **Settings → Environments → New environment** `prod`:

* Required reviewers: yourself
* Prevent self-review: off (single maintainer)
* Deployment branches and tags: selected branches, `main` only

### 5. Protect `main`

Under **Settings → Rules → Rulesets → New branch ruleset**, targeting `main`:

* Restrict deletions, block force pushes
* Require a pull request before merging
* Require status checks to pass: `pre-commit`, `pytest`, `terragrunt plan`

### 6. Turn on the security features

* **Settings → Advanced Security**: secret scanning with push protection, Dependabot alerts and security updates.
* **Settings → Actions → General**:
  * Workflow permissions: read repository contents.
  * Fork pull request workflows: require approval for all external contributors.

## Verification

Open a pull request with any small change.

Expected: `pre-commit`, `pytest` and `terragrunt plan` succeed. The plan log shows `(sensitive value)` for the email addresses and `***` instead of the account id.

Then run **Actions → Deploy → Run workflow** on `main`. Expected: the run waits for approval in `prod`, and the apply succeeds after approval.

## Rollback

Delete the roles and the provider again. CI then loses AWS access, nothing else changes:

```bash
cd live/bootstrap/github-oidc
terragrunt destroy
```

## Notes

* The plan role only trusts `pull_request` and `refs/heads/main`. Plans on other branches without a pull request fail by design.
* The apply role cannot change `github-actions-*` roles. Changes to `modules/github-oidc` always need a local apply with admin credentials.
* An AWS account id is not a secret in the strict sense. It is still masked, so it is not published together with the resource names.

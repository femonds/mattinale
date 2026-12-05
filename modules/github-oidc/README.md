# Module: github-oidc

Lets GitHub Actions deploy without long-lived AWS keys. It creates the
GitHub OIDC identity provider and two roles:

* **plan**: `ReadOnlyAccess`, assumable from pull requests and pushes to
  `main` of exactly one repository.
* **apply**: assumable only from jobs in one GitHub environment (default
  `prod`). Limited to the project's services in one region, to IAM roles
  prefixed with the project name and to the Terraform state bucket. It can
  never read or write secret values.

The roles are named `github-actions-<project>-*` on purpose: the apply role
may only manage roles named `<project>-*`, so it cannot widen its own
permissions. Apply this module once, locally, with admin credentials (see
`docs/runbook/github-repository-setup.md`).

<!-- BEGIN_TF_DOCS -->
## Requirements

| Name | Version |
| ---- | ------- |
| <a name="requirement_terraform"></a> [terraform](#requirement\_terraform) | >= 1.5 |
| <a name="requirement_aws"></a> [aws](#requirement\_aws) | ~> 5.81 |

## Providers

| Name | Version |
| ---- | ------- |
| <a name="provider_aws"></a> [aws](#provider\_aws) | ~> 5.81 |

## Modules

No modules.

## Resources

| Name | Type |
| ---- | ---- |
| [aws_iam_openid_connect_provider.github](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/iam_openid_connect_provider) | resource |
| [aws_iam_role.apply](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/iam_role) | resource |
| [aws_iam_role.plan](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/iam_role) | resource |
| [aws_iam_role_policy.apply](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/iam_role_policy) | resource |
| [aws_iam_role_policy_attachment.plan_read_only](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/iam_role_policy_attachment) | resource |
| [aws_caller_identity.current](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/data-sources/caller_identity) | data source |
| [aws_iam_policy_document.apply](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/data-sources/iam_policy_document) | data source |
| [aws_iam_policy_document.apply_trust](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/data-sources/iam_policy_document) | data source |
| [aws_iam_policy_document.plan_trust](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/data-sources/iam_policy_document) | data source |

## Inputs

| Name | Description | Type | Default | Required |
| ---- | ----------- | ---- | ------- | :------: |
| <a name="input_aws_region"></a> [aws\_region](#input\_aws\_region) | The only region the apply role may act in | `string` | `"eu-central-1"` | no |
| <a name="input_deploy_environment"></a> [deploy\_environment](#input\_deploy\_environment) | GitHub environment whose jobs may assume the apply role | `string` | `"prod"` | no |
| <a name="input_github_repository"></a> [github\_repository](#input\_github\_repository) | GitHub repository allowed to assume the roles, as owner/name | `string` | n/a | yes |
| <a name="input_project_name"></a> [project\_name](#input\_project\_name) | Project prefix; the apply role may only manage IAM roles and the state bucket carrying it | `string` | `"mattinale"` | no |

## Outputs

| Name | Description |
| ---- | ----------- |
| <a name="output_apply_role_name"></a> [apply\_role\_name](#output\_apply\_role\_name) | Role assumed by the deploy job in the GitHub environment |
| <a name="output_plan_role_name"></a> [plan\_role\_name](#output\_plan\_role\_name) | Read-only role assumed by the plan job |
<!-- END_TF_DOCS -->

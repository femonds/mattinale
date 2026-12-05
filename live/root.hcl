# Root Terragrunt configuration. Child units include this file and inherit
# the remote state backend, the generated AWS provider, and common inputs.

locals {
  aws_region   = "eu-central-1"
  project_name = "mattinale"
}

# Remote state in S3 with native S3 state locking (Terraform >= 1.10).
# For older Terraform, drop use_lockfile and add:
#   dynamodb_table = "<your-lock-table>"
#
# The bucket name is derived from the caller's AWS account id so it stays
# globally unique without a manual placeholder. get_aws_account_id() calls
# STS at parse time, so valid AWS credentials must already be configured.
# Terragrunt creates the bucket itself on the first `terragrunt init` if it
# doesn't exist yet (versioning, SSE, blocked public access and an
# enforced-TLS bucket policy are all applied by default), which solves the
# chicken-and-egg problem of provisioning the state backend with Terraform.
remote_state {
  backend = "s3"

  generate = {
    path      = "backend.tf"
    if_exists = "overwrite_terragrunt"
  }

  config = {
    bucket       = "${local.project_name}-tfstate-${get_aws_account_id()}-${local.aws_region}-an"
    key          = "${path_relative_to_include()}/terraform.tfstate"
    region       = local.aws_region
    encrypt      = true
    use_lockfile = true

    s3_bucket_tags = {
      Project   = local.project_name
      ManagedBy = "terragrunt"
    }
  }
}

# The provider is generated here instead of living in the module, so the
# module stays backend- and provider-agnostic.
generate "provider" {
  path      = "provider.tf"
  if_exists = "overwrite_terragrunt"
  contents  = <<EOF
provider "aws" {
  region = "${local.aws_region}"

  default_tags {
    tags = {
      Project   = "${local.project_name}"
      ManagedBy = "terragrunt"
    }
  }
}
EOF
}

# Inputs shared by every unit that includes this root.
inputs = {
  aws_region   = local.aws_region
  project_name = local.project_name
}

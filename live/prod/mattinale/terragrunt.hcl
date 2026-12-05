include "root" {
  path = find_in_parent_folders("root.hcl")
}

terraform {
  source = "${get_repo_root()}/modules/mattinale"
}

# Private values come from the environment, never from this public repo:
# locally from .envrc (see .envrc.example), in CI from GitHub secrets.
inputs = {
  digest_sender_email    = get_env("MATTINALE_DIGEST_SENDER_EMAIL")
  digest_recipient_email = get_env("MATTINALE_DIGEST_RECIPIENT_EMAIL")

  # schedule_expression = "cron(30 6 * * ? *)"  # 06:30 Europe/Berlin
  # db_max_capacity     = 1
}

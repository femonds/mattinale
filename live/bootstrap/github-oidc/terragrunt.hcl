include "root" {
  path = find_in_parent_folders("root.hcl")
}

terraform {
  source = "${get_repo_root()}/modules/github-oidc"
}

# Applied once, locally, with admin credentials. CI cannot change this unit:
# its roles are deliberately outside the apply role's IAM scope.
inputs = {
  github_repository = get_env("MATTINALE_GITHUB_REPOSITORY")
}

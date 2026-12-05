variable "project_name" {
  description = "Project prefix; the apply role may only manage IAM roles and the state bucket carrying it"
  type        = string
  default     = "mattinale"
}

variable "aws_region" {
  description = "The only region the apply role may act in"
  type        = string
  default     = "eu-central-1"
}

variable "github_repository" {
  description = "GitHub repository allowed to assume the roles, as owner/name"
  type        = string

  validation {
    condition     = can(regex("^[A-Za-z0-9-]+/[A-Za-z0-9._-]+$", var.github_repository))
    error_message = "github_repository must have the form owner/name."
  }
}

variable "deploy_environment" {
  description = "GitHub environment whose jobs may assume the apply role"
  type        = string
  default     = "prod"
}

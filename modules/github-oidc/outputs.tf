output "plan_role_name" {
  description = "Read-only role assumed by the plan job"
  value       = aws_iam_role.plan.name
}

output "apply_role_name" {
  description = "Role assumed by the deploy job in the GitHub environment"
  value       = aws_iam_role.apply.name
}

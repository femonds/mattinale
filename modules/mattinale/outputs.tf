output "db_cluster_arn" {
  description = "Aurora cluster ARN (used by the Data API)"
  value       = aws_rds_cluster.this.arn
}

output "db_secret_arn" {
  description = "Secrets Manager ARN of the managed DB master credentials"
  value       = aws_rds_cluster.this.master_user_secret[0].secret_arn
}

output "mistral_secret_arn" {
  description = "Secrets Manager ARN of the Mistral API key; set its value out-of-band"
  value       = aws_secretsmanager_secret.mistral_api_key.arn
}

output "lambda_function_name" {
  description = "Name of the deployed Lambda function"
  value       = aws_lambda_function.this.function_name
}

output "schedule_name" {
  description = "Name of the EventBridge Scheduler schedule invoking the Lambda daily"
  value       = aws_scheduler_schedule.daily.name
}

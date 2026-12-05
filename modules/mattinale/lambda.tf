data "archive_file" "lambda" {
  type        = "zip"
  source_dir  = "${path.module}/src"
  output_path = "${path.module}/build/lambda.zip"
}

resource "aws_lambda_function" "this" {
  function_name    = var.project_name
  role             = aws_iam_role.lambda.arn
  runtime          = "python3.12"
  handler          = "handler.main"
  filename         = data.archive_file.lambda.output_path
  source_code_hash = data.archive_file.lambda.output_base64sha256
  timeout          = 300
  memory_size      = 256

  environment {
    variables = {
      DB_CLUSTER_ARN     = aws_rds_cluster.this.arn
      DB_SECRET_ARN      = aws_rds_cluster.this.master_user_secret[0].secret_arn
      DB_NAME            = aws_rds_cluster.this.database_name
      MISTRAL_SECRET_ARN = aws_secretsmanager_secret.mistral_api_key.arn
      SENDER_EMAIL       = var.digest_sender_email
      RECIPIENT_EMAIL    = var.digest_recipient_email
    }
  }
}

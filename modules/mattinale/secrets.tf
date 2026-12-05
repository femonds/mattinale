# Terraform creates only the empty secret. The value is set out-of-band
# after the first apply, so it never enters Terraform code or state:
#
#   aws secretsmanager put-secret-value --secret-id mattinale/mistral-api-key \
#     --secret-string '<your-key>'
resource "aws_secretsmanager_secret" "mistral_api_key" {
  name        = "${var.project_name}/mistral-api-key"
  description = "Mistral API key, value set out-of-band via the AWS CLI"
}

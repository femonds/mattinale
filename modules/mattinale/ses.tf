resource "aws_ses_email_identity" "sender" {
  email = var.digest_sender_email
}

# While the account is in the SES sandbox the recipient must be verified too.
# Remove this once you request SES production access.
resource "aws_ses_email_identity" "recipient" {
  email = var.digest_recipient_email
}

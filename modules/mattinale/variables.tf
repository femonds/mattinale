variable "project_name" {
  description = "Prefix used for all resource names"
  type        = string
  default     = "mattinale"
}

variable "schedule_expression" {
  description = "EventBridge Scheduler cron expression, evaluated in Europe/Berlin"
  type        = string
  default     = "cron(30 6 * * ? *)"
}

variable "digest_sender_email" {
  description = "Verified SES sender address for the digest"
  type        = string
  sensitive   = true
}

variable "digest_recipient_email" {
  description = "Recipient of the daily digest"
  type        = string
  sensitive   = true
}

variable "db_min_capacity" {
  description = "Aurora Serverless v2 minimum ACU. 0 enables scale-to-zero / auto-pause."
  type        = number
  default     = 0
}

variable "db_max_capacity" {
  description = "Aurora Serverless v2 maximum ACU"
  type        = number
  default     = 1
}

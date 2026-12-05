"""Entry point for Mattinale.

This is a scaffold. The real implementation should:
  1. Postino: read incoming newsletters that SES Inbound stored in S3 and
     filter them by the allowed-sender list.
  2. Barista: summarize each newsletter via the Mistral API (key from the
     Secrets Manager secret in MISTRAL_SECRET_ARN) and store the result in
     Aurora via the RDS Data API (DB_CLUSTER_ARN / DB_SECRET_ARN), using a
     tsvector column for full-text search.
  3. Alba: send the daily digest through SES (SENDER_EMAIL -> RECIPIENT_EMAIL).

No secrets are hardcoded: every credential is resolved at runtime from
Secrets Manager using the ARNs passed in as environment variables.
"""

import os


def main(event, context):
    # TODO: implement the pipeline described above.
    return {
        "status": "not_implemented",
        "db_cluster_arn": os.environ.get("DB_CLUSTER_ARN"),
    }

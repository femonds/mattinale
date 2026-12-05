# Reuse the account's default VPC so no networking has to be provisioned.
# Aurora still needs a subnet group, but Lambda reaches the DB via the
# Data API (IAM-authenticated HTTPS), not over the network.
data "aws_vpc" "default" {
  default = true
}

data "aws_subnets" "default" {
  filter {
    name   = "vpc-id"
    values = [data.aws_vpc.default.id]
  }
}

resource "aws_db_subnet_group" "this" {
  name       = "${var.project_name}-db"
  subnet_ids = data.aws_subnets.default.ids
}

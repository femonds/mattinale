# Aurora Serverless v2 PostgreSQL.
# min_capacity = 0 lets the cluster pause when idle: you then pay only for
# storage. First query after a pause has a ~15s cold start, fine for a daily job.
resource "aws_rds_cluster" "this" {
  cluster_identifier = "${var.project_name}-db"
  engine             = "aurora-postgresql"
  engine_mode        = "provisioned"
  engine_version     = "16.6"
  database_name      = "newsletter"

  master_username = "app"

  # Master password is generated and stored in Secrets Manager by RDS.
  # It is never present in Terraform code or state.
  manage_master_user_password = true

  db_subnet_group_name = aws_db_subnet_group.this.name

  # RDS Data API: query from outside the VPC, so Lambda needs no VPC wiring
  # and no NAT gateway.
  enable_http_endpoint = true

  serverlessv2_scaling_configuration {
    min_capacity = var.db_min_capacity
    max_capacity = var.db_max_capacity
  }

  skip_final_snapshot = true
}

resource "aws_rds_cluster_instance" "this" {
  cluster_identifier = aws_rds_cluster.this.id
  instance_class     = "db.serverless"
  engine             = aws_rds_cluster.this.engine
  engine_version     = aws_rds_cluster.this.engine_version
}

# test-project-aws-databricks-pipeline
Test project aims to build a data pipeline where a small producer app running in a Kubernetes cluster generates streaming-ish JSON events and writes them to S3. Databricks PySpark job to ingest from S3, transform &amp; clean, and write delta back to S3. All infra is provisioned with Terraform.

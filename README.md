# Mock project to test out AWS & Databricks pipeline
Test project aims to build a data pipeline where a small producer app running in a Kubernetes cluster generates streaming-ish JSON events and writes them to S3. Databricks PySpark job to ingest from S3, transform &amp; clean, and write delta back to S3. All infra is provisioned with Terraform.

Goals:
- Provision AWS infra with Terraform (VPC, S3, EKS, IAM)

- Configure EKS and run a containerized Python producer on Kubernetes

- Provision Databricks workspace & resources via Terraform

- Write a PySpark job on Databricks that reads from S3, does transformations, writes Delta Lake tables

- Basic deployment workflow and short notes on monitoring / cleanup

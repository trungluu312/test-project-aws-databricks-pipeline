provider "aws" {
  region = var.region
}

resource "aws_s3_bucket" "aws-databricks" {
  bucket = var.bucket_name
}

module "vpc" {
    source = "terraform-aws-modules/vpc/aws"

    name = "data-pipeline-vpc"
    cidr = "10.0.0.0/16"

    azs = ["eu-central-1a", "eu-central-1b"]
    public_subnets  = ["10.0.1.0/24", "10.0.2.0/24"]
    private_subnets = ["10.0.3.0/24", "10.0.4.0/24"]


    enable_nat_gateway = false
    enable_vpn_gateway = false

    tags = {
        Terraform = "true"
        Environment = "dev"
    }
}

module "eks" {
  source  = "terraform-aws-modules/eks/aws"
  version = "~> 21.0"

  name               = "data-pipeline-eks"
  kubernetes_version = "1.33"

  # Optional
  endpoint_public_access = true

  # Optional: Adds the current caller identity as an administrator via cluster access entry
  enable_cluster_creator_admin_permissions = true

  compute_config = {
    enabled    = true
    node_pools = ["general-purpose"]
  }

  vpc_id     = module.vpc.vpc_id
  subnet_ids = module.vpc.private_subnets

  tags = {
    Environment = "dev"
    Terraform   = "true"
  }
}
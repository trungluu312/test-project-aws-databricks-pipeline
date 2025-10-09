variable "bucket_name" {
  description = "The name of the S3 bucket"
  type        = string
}

variable "region" {
  description = "AWS region to deploy resources"
  type        = string
  default     = "eu-central-1"
}

variable "environment" {
    description = "Environment name"
    type = string
    default = "dev"
}

variable "eks_cluster_name" {
  description = "Name of the EKS cluster"
  type        = string
}
output "ecr_repository_url" {
  description = "ECR repository URL"
  value       = aws_ecr_repository.order_producer.repository_url
}

output "ecr_repository_arn" {
  description = "ECR repository ARN"
  value       = aws_ecr_repository.order_producer.arn
}

output "region" {
  description = "AWS region"
  value       = var.region
}

output "aws_account_id" {
  description = "AWS account ID"
  value       = data.aws_caller_identity.current.account_id
}

output "eks_cluster_name" {
  description = "EKS cluster ID"
  value       = module.eks.cluster_name
}

output "docker_login_command" {
  description = "Command to login to ECR"
  value       = "aws ecr get-login-password --region ${var.region} | docker login --username AWS --password-stdin ${aws_ecr_repository.order_producer.repository_url}"
}

output "docker_push_commands" {
  description = "Commands to build and push Docker image"
  value = <<-EOT
    # Build the image
    docker build -t order-producer:latest .
    
    # Tag for ECR
    docker tag order-producer:latest ${aws_ecr_repository.order_producer.repository_url}:latest
    
    # Login to ECR
    aws ecr get-login-password --region ${var.region} | docker login --username AWS --password-stdin ${aws_ecr_repository.order_producer.repository_url}
    
    # Push to ECR
    docker push ${aws_ecr_repository.order_producer.repository_url}:latest
  EOT
}
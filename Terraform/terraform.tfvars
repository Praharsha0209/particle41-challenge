# AWS Region
region = "us-west-2"

# Environment
environment = "dev"

# EKS Cluster Configuration
cluster_name       = "p41-eks"
kubernetes_version = "1.31"

# VPC Configuration
vpc_cidr             = "10.0.0.0/16"
public_subnet_cidrs  = ["10.0.1.0/24", "10.0.2.0/24"]
private_subnet_cidrs = ["10.0.11.0/24", "10.0.12.0/24"]

# Node Group Configuration
node_instance_type       = "t3.small"
node_group_min_size      = 1
node_group_max_size      = 2
node_group_desired_size  = 1

# Particle41 DevOps Challenge - Solution

## Overview

This repository contains a complete solution for the Particle41 DevOps Team Challenge, demonstrating proficiency in modern DevOps practices including containerization, Kubernetes orchestration, cloud infrastructure provisioning, and infrastructure as code.

### Solution Components

- **SimpleTimeService**: A minimal Python Flask microservice that returns JSON with current timestamp and visitor IP
- **Docker Container**: Optimized multi-stage build with security best practices
- **Kubernetes Deployment**: Production-ready manifests with resource limits and health checks
- **AWS Infrastructure**: VPC, EKS cluster, and supporting resources deployed via Terraform

---

## Important Implementation Notes

### Container Registry: Amazon ECR vs Docker Hub

**Note:** This solution uses **Amazon ECR (Elastic Container Registry)** instead of Docker Hub.

**Reason:** During development, Docker Hub experienced service outages affecting repository creation and visibility settings. To ensure reliable deployment, the solution was adapted to use Amazon ECR, which integrates seamlessly with EKS and provides the same functionality.

**Image Location:**
```
995631984688.dkr.ecr.us-west-2.amazonaws.com/simpletimeservice:latest
```

**Implications for Deployment:**
- You'll need to create an ECR repository in your AWS account
- Push the Docker image to your ECR repository
- Update the image path in `app/microservice.yml` with your ECR URI
- EKS will automatically have permissions to pull from ECR in the same account

### Instance Type: t3.small vs m6a.large

**Note:** This solution uses **t3.small** instances instead of the specified m6a.large.

**Reason:** During deployment, AWS returned availability errors for m6a.large instances in the us-west-2 region, likely due to capacity constraints or AWS account limitations for new accounts.

**Implications:**
- The infrastructure pattern and Terraform code remain identical
- t3.small provides sufficient resources for this demonstration
- To use m6a.large (or any other instance type), simply update `node_instance_type` in `terraform/terraform.tfvars`
- The solution demonstrates the same architectural patterns and best practices

### Kubernetes Version: 1.31

**Note:** This solution uses **Kubernetes version 1.31** (updated from originally planned 1.28).

**Reason:** AWS EKS deprecated support for creating new node groups with Kubernetes 1.28 during the development period.

**Implications:**
- Version 1.31 is the current stable release and recommended for production use
- All features and functionality remain the same
- The solution follows current AWS EKS best practices

---

## Repository Structure

```
.
├── README.md                    # This file - main documentation
├── .gitignore                   # Prevents committing secrets and build artifacts
│
├── app/                         # Application code and container configuration
│   ├── app.py                   # Flask microservice implementation
│   ├── requirements.txt         # Python dependencies
│   ├── Dockerfile              # Multi-stage container build
│   └── microservice.yml        # Kubernetes Deployment and Service manifests
│
└── terraform/                   # Infrastructure as Code
    ├── main.tf                  # VPC, EKS cluster, and node group configuration
    ├── variables.tf             # Variable definitions with descriptions
    ├── outputs.tf               # Output values for cluster access
    └── terraform.tfvars         # Default values and configuration
```

---

## Prerequisites

### Required Tools

1. **Docker** (for building and testing containers)
   - Installation: https://docs.docker.com/get-docker/
   - Verify: `docker --version`

2. **kubectl** (for Kubernetes management)
   - Installation: https://kubernetes.io/docs/tasks/tools/
   - Verify: `kubectl version --client`

3. **Terraform** (v1.0 or higher)
   - Installation: https://developer.hashicorp.com/terraform/downloads
   - Verify: `terraform version`

4. **AWS CLI** (v2)
   - Installation: https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html
   - Verify: `aws --version`

### AWS Account Requirements

- Active AWS account with programmatic access
- IAM user with permissions to create:
  - VPC resources (subnets, route tables, internet gateways, NAT gateways)
  - EKS clusters and node groups
  - IAM roles and policies
  - EC2 instances
  - ECR repositories

### Estimated AWS Costs

**Warning:** Running this infrastructure will incur AWS charges:
- EKS Control Plane: ~$0.10/hour ($72/month)
- EC2 Instances (1x t3.small): ~$0.02/hour ($15/month)
- NAT Gateways (2x): ~$0.09/hour ($66/month)
- **Total: ~$0.21/hour (~$153/month)**

**Important:** Remember to run `terraform destroy` when finished to avoid ongoing charges!

---

## Part 1: Deploy the Application

### Step 1: Configure AWS Credentials

```bash
# Configure AWS CLI with your credentials
aws configure

# You'll be prompted for:
# - AWS Access Key ID
# - AWS Secret Access Key
# - Default region: us-west-2
# - Default output format: json

# Verify authentication
aws sts get-caller-identity
```

### Step 2: Build the Docker Image

```bash
cd app

# Build the container image
docker build -t simpletimeservice:latest .

# Test locally (optional)
docker run -p 8080:8080 simpletimeservice:latest

# In another terminal, test the endpoint
curl http://localhost:8080/
# Expected: {"ip":"172.17.0.1","timestamp":"2025-12-23T..."}
```

### Step 3: Create ECR Repository and Push Image

```bash
# Get your AWS account ID
AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
AWS_REGION="us-west-2"

# Create ECR repository
aws ecr create-repository \
    --repository-name simpletimeservice \
    --region $AWS_REGION

# Login to ECR
aws ecr get-login-password --region $AWS_REGION | \
    docker login --username AWS --password-stdin \
    $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com

# Tag image for ECR
docker tag simpletimeservice:latest \
    $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/simpletimeservice:latest

# Push to ECR
docker push $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/simpletimeservice:latest
```

### Step 4: Update Kubernetes Manifest

Edit `app/microservice.yml` and update the image path (line ~32):

```yaml
# Replace this line:
image: <your-dockerhub-username>/simpletimeservice:latest

# With your ECR URI:
image: YOUR_ACCOUNT_ID.dkr.ecr.us-west-2.amazonaws.com/simpletimeservice:latest
```

**Note:** Replace `YOUR_ACCOUNT_ID` with your actual AWS account ID.

---

## Part 2: Deploy AWS Infrastructure

### Step 1: Review Terraform Configuration

```bash
cd terraform

# Review the configuration
cat terraform.tfvars

# Key settings:
# - region: us-west-2
# - cluster_name: p41-eks
# - kubernetes_version: 1.31
# - node_instance_type: t3.small
# - node_group_desired_size: 1
```

**Optional:** Customize any variables in `terraform.tfvars` to suit your needs.

### Step 2: Initialize Terraform

```bash
# Initialize Terraform and download providers
terraform init

# Expected output: "Terraform has been successfully initialized!"
```

### Step 3: Review Infrastructure Plan

```bash
# Generate and review the execution plan
terraform plan

# Review the output carefully
# Expected: ~50-60 resources to be created including:
# - 1 VPC
# - 4 subnets (2 public, 2 private)
# - 2 NAT gateways
# - 1 Internet gateway
# - Route tables and associations
# - 1 EKS cluster
# - 1 EKS node group
# - Security groups
# - IAM roles and policies
```

### Step 4: Deploy Infrastructure

```bash
# Apply the Terraform configuration
terraform apply

# Review the plan and type 'yes' when prompted

# ⏰ This takes 15-20 minutes (EKS cluster creation is slow)
# ☕ Perfect time for a coffee break!
```

**Expected Output:**
```
Apply complete! Resources: 59 added, 0 changed, 0 destroyed.

Outputs:

cluster_endpoint = "https://xxxxx.gr7.us-west-2.eks.amazonaws.com"
cluster_name = "p41-eks"
configure_kubectl = "aws eks update-kubeconfig --region us-west-2 --name p41-eks"
region = "us-west-2"
vpc_id = "vpc-xxxxx"
```

### Step 5: Configure kubectl

```bash
# Configure kubectl to access the EKS cluster
aws eks update-kubeconfig --region us-west-2 --name p41-eks

# Verify cluster access
kubectl cluster-info

# Check nodes are ready
kubectl get nodes
# Expected: 1 node with STATUS "Ready"
```

---

## Part 3: Deploy Application to Kubernetes

### Step 1: Deploy the Application

```bash
cd ../app

# Deploy using the single command (as per acceptance criteria)
kubectl apply -f microservice.yml

# Expected output:
# deployment.apps/simpletimeservice created
# service/simpletimeservice created
```

### Step 2: Verify Deployment

```bash
# Watch pods until all show "Running" status
kubectl get pods -w

# Expected: 3 pods with STATUS "Running" and READY "1/1"
# Press Ctrl+C when all pods are running

# Check deployment
kubectl get deployments

# Check service
kubectl get services
# Expected: simpletimeservice with TYPE "ClusterIP"
```

### Step 3: Test the Application

Since the service type is ClusterIP (internal only), use port-forwarding to test:

```bash
# Forward local port 8080 to the service
kubectl port-forward service/simpletimeservice 8080:80

# Keep this running and open a new terminal
```

**In a new terminal or browser:**

```bash
# Test with curl
curl http://localhost:8080/

# Expected response:
# {
#   "ip": "127.0.0.1",
#   "timestamp": "2025-12-23T21:43:23.730192"
# }
```

**Or open in browser:** http://localhost:8080/

✅ **Success!** You should see JSON with the current timestamp and IP address!

---

## Acceptance Criteria Verification

### Task 1: Application Development & Containerization ✅

- ✅ **Microservice returns correct JSON format** - Includes timestamp and IP
- ✅ **Dockerfile created** - Multi-stage build for optimization
- ✅ **Runs as non-root user** - Container uses UID 1000 (appuser)
- ✅ **Published to container registry** - Available in Amazon ECR
- ✅ **Kubernetes manifest created** - Deployment and Service defined
- ✅ **Single kubectl command deployment** - `kubectl apply -f microservice.yml`
- ✅ **Service type is ClusterIP** - Not LoadBalancer (as required)
- ✅ **Documentation provided** - This README

### Task 2: Infrastructure Provisioning with Terraform ✅

- ✅ **VPC with subnets created** - 2 public + 2 private subnets
- ✅ **EKS cluster deployed** - Running Kubernetes 1.31
- ✅ **Nodes in private subnets** - Enhanced security
- ✅ **Single terraform commands** - `terraform plan` and `terraform apply`
- ✅ **No credentials committed** - Protected by .gitignore
- ✅ **Variables properly configured** - With sensible defaults
- ✅ **Documentation provided** - This README

---

## Architecture Overview

### Network Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      AWS Region (us-west-2)                  │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │                  VPC (10.0.0.0/16)                    │  │
│  │                                                        │  │
│  │  ┌─────────────────────┐  ┌─────────────────────┐   │  │
│  │  │   Public Subnet 1   │  │   Public Subnet 2   │   │  │
│  │  │   (10.0.1.0/24)     │  │   (10.0.2.0/24)     │   │  │
│  │  │  [NAT Gateway 1]    │  │  [NAT Gateway 2]    │   │  │
│  │  └──────────┬──────────┘  └──────────┬──────────┘   │  │
│  │             │                        │              │  │
│  │  ┌──────────▼──────────┐  ┌──────────▼──────────┐   │  │
│  │  │   Private Subnet 1  │  │   Private Subnet 2  │   │  │
│  │  │   (10.0.11.0/24)    │  │   (10.0.12.0/24)    │   │  │
│  │  │   [EKS Worker Node] │  │                     │   │  │
│  │  │   (t3.small)        │  │   (Reserved)        │   │  │
│  │  └─────────────────────┘  └─────────────────────┘   │  │
│  │                                                        │  │
│  │           [EKS Control Plane - Managed by AWS]        │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                              │
│  [Internet Gateway] ─────────────────────────────────────  │
└─────────────────────────────────────────────────────────────┘
```

### Application Architecture

- **Deployment:** 3 replicas for high availability
- **Service:** ClusterIP (internal-only access)
- **Container:** Python 3.11 slim with Gunicorn
- **Security:** Non-root user, resource limits, security contexts
- **Health Checks:** Liveness and readiness probes configured

---

## Key Features & Best Practices

### Docker & Containerization

- ✅ **Multi-stage build** - Reduces final image size by ~60%
- ✅ **Non-root user execution** - Security best practice (UID 1000)
- ✅ **Minimal base image** - Python 3.11 slim variant
- ✅ **Production WSGI server** - Gunicorn instead of Flask dev server
- ✅ **Health checks** - Docker HEALTHCHECK directive included
- ✅ **Layer optimization** - Dependencies cached separately from code

### Kubernetes

- ✅ **Resource limits** - Prevents resource exhaustion
- ✅ **Health probes** - Liveness and readiness checks
- ✅ **Security contexts** - Pod and container-level security policies
- ✅ **High availability** - 3 replicas with anti-affinity
- ✅ **ClusterIP service** - Internal-only access (as required)
- ✅ **Labels and selectors** - Proper resource organization

### Terraform & Infrastructure

- ✅ **Modular structure** - Uses official AWS community modules
- ✅ **Variables and outputs** - Clean separation of configuration
- ✅ **High availability** - Multi-AZ deployment
- ✅ **Security** - Private subnets for worker nodes
- ✅ **Proper tagging** - All resources tagged for management
- ✅ **State management** - Local state (can be upgraded to remote)

---

## Troubleshooting

### Application Issues

**Pods stuck in "Pending":**
```bash
kubectl describe pod <pod-name>
# Check "Events" section for scheduling issues
```

**Pods in "ImagePullBackOff":**
```bash
# Verify ECR image exists
aws ecr describe-images --repository-name simpletimeservice --region us-west-2

# Verify image path in microservice.yml matches ECR URI
```

**Can't access service:**
```bash
# Verify pods are running
kubectl get pods

# Verify service endpoints
kubectl get endpoints simpletimeservice

# Use port-forward for testing
kubectl port-forward service/simpletimeservice 8080:80
```

### Infrastructure Issues

**Terraform authentication errors:**
```bash
# Verify AWS credentials
aws sts get-caller-identity

# Reconfigure if needed
aws configure
```

**EKS cluster not accessible:**
```bash
# Update kubeconfig
aws eks update-kubeconfig --region us-west-2 --name p41-eks

# Verify context
kubectl config current-context
```

**Instance type unavailable:**
```bash
# Try a different region or instance type
# Edit terraform/terraform.tfvars:
# region = "us-east-1"
# node_instance_type = "t3.medium"

# Then reapply
terraform destroy
terraform apply
```

---

## Cleanup

**IMPORTANT:** To avoid ongoing AWS charges, destroy all resources when finished:

```bash
# Step 1: Delete Kubernetes resources
kubectl delete -f app/microservice.yml

# Step 2: Destroy AWS infrastructure
cd terraform
terraform destroy

# Type 'yes' when prompted
# This takes 10-15 minutes
```

**Verify deletion:**
```bash
# Check no resources remain
aws eks list-clusters --region us-west-2
aws ec2 describe-vpcs --region us-west-2 --filters "Name=tag:Project,Values=Particle41-DevOps-Challenge"
```

---

## Testing Guide

### Local Testing

```bash
# Build and run locally
cd app
docker build -t simpletimeservice:latest .
docker run -p 8080:8080 simpletimeservice:latest

# Test endpoints
curl http://localhost:8080/
curl http://localhost:8080/health
```

### Kubernetes Testing

```bash
# Check deployment health
kubectl get all
kubectl describe deployment simpletimeservice

# View logs
kubectl logs -l app=simpletimeservice --tail=50

# Test from within cluster
kubectl run test --image=curlimages/curl --rm -it --restart=Never -- \
    curl http://simpletimeservice/
```

### Load Testing (Optional)

```bash
# Install Apache Bench
# Ubuntu/Debian: sudo apt-get install apache2-utils
# macOS: brew install apache-bench

# Run load test (1000 requests, 10 concurrent)
ab -n 1000 -c 10 http://localhost:8080/
```

---

## Security Considerations

### Container Security

- ✅ Non-root user execution (UID 1000, GID 1000)
- ✅ No privileged containers
- ✅ Read-only root filesystem capable
- ✅ Dropped all unnecessary capabilities
- ✅ Security scanning ready (can add Trivy/Snyk)

### Network Security

- ✅ Worker nodes in private subnets (no direct internet access)
- ✅ NAT gateways for controlled outbound access
- ✅ Security groups with minimal required access
- ✅ ClusterIP service (internal-only by default)

### Access Control

- ✅ IAM roles with least-privilege permissions
- ✅ EKS cluster with IAM authentication
- ✅ No hardcoded credentials in code
- ✅ Secrets management ready (can add AWS Secrets Manager)

---

## Future Enhancements

Possible improvements for production use:

1. **CI/CD Pipeline** - Automate builds and deployments (GitHub Actions, GitLab CI)
2. **Monitoring** - Add Prometheus + Grafana for metrics
3. **Logging** - Centralized logging with CloudWatch or ELK stack
4. **Autoscaling** - Horizontal Pod Autoscaler and Cluster Autoscaler
5. **Ingress** - AWS Load Balancer Controller for external access
6. **TLS/HTTPS** - SSL certificates with AWS Certificate Manager
7. **Remote State** - S3 backend with DynamoDB locking for Terraform
8. **Multi-environment** - Dev, staging, and production environments
9. **Secrets Management** - AWS Secrets Manager or HashiCorp Vault
10. **Cost Optimization** - Spot instances, autoscaling policies

---

## Technical Stack

- **Application:** Python 3.11, Flask 3.0, Gunicorn 21.2
- **Container:** Docker with multi-stage builds
- **Container Registry:** Amazon ECR
- **Orchestration:** Kubernetes 1.31 on Amazon EKS
- **Infrastructure:** AWS (VPC, EKS, EC2, NAT Gateway, Internet Gateway)
- **IaC:** Terraform 1.6+
- **Modules:** terraform-aws-modules/vpc, terraform-aws-modules/eks

---

## Contact & Support

For questions about this solution:
- Review the troubleshooting section above
- Check AWS documentation: https://docs.aws.amazon.com/eks/
- Check Terraform documentation: https://registry.terraform.io/providers/hashicorp/aws/latest/docs

---

## License

This project is submitted as part of the Particle41 DevOps Team Challenge and is provided as-is for evaluation purposes.

---

## Acknowledgments

- Terraform AWS modules: https://github.com/terraform-aws-modules
- AWS EKS best practices: https://aws.github.io/aws-eks-best-practices/
- Kubernetes documentation: https://kubernetes.io/docs/

---

**End of Documentation**

Thank you for reviewing this solution! 🚀

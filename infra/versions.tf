# Which Terraform and which plugins ("providers") this project needs.
# `terraform init` reads this file and downloads the providers.

terraform {
  required_version = ">= 1.10"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.6"
    }
  }

  # OPTIONAL: keep the state file in S3 instead of on your laptop.
  # Leave this commented out while you learn. See "Remote state" in AWS-DEPLOY-STEPS.md.
  # backend "s3" {
  #   bucket       = "mathemus-ai-tfstate-REPLACE-ME"
  #   key          = "mathemus-ai/terraform.tfstate"
  #   region       = "us-east-1"
  #   use_lockfile = true
  # }
}

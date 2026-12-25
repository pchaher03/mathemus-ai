# How Terraform talks to AWS. Credentials come from your AWS CLI profile
# (export AWS_PROFILE=mathemus-ai), never from this file.

provider "aws" {
  region = var.region

  # Every resource gets these tags, so you can find everything Mathemus AI in the AWS console
  # (and in Billing > Cost Explorer, filtered by tag).
  default_tags {
    tags = {
      Project   = var.project
      ManagedBy = "terraform"
    }
  }
}

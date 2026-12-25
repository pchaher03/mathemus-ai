# ECR = Elastic Container Registry: a private Docker Hub in your account.
# You push the backend image here; Lambda pulls it from here.

resource "aws_ecr_repository" "api" {
  name                 = "${var.project}-api"
  image_tag_mutability = "MUTABLE"
  force_delete         = true # lets `terraform destroy` delete it even with images inside

  image_scanning_configuration {
    scan_on_push = true # free basic scan for known vulnerabilities
  }
}

# Only keep the 5 newest images, so old ones don't cost storage forever.
resource "aws_ecr_lifecycle_policy" "api" {
  repository = aws_ecr_repository.api.name

  policy = jsonencode({
    rules = [{
      rulePriority = 1
      description  = "Keep the last 5 images"
      selection = {
        tagStatus   = "any"
        countType   = "imageCountMoreThan"
        countNumber = 5
      }
      action = { type = "expire" }
    }]
  })
}

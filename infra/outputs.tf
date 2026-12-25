# Values printed after `terraform apply`. See them again any time with `terraform output`.

output "site_url" {
  description = "Open this in your browser. Also the VITE_API_URL for the frontend build."
  value       = "https://${aws_cloudfront_distribution.site.domain_name}"
}

output "ecr_repository_url" {
  description = "Where to push the backend Docker image."
  value       = aws_ecr_repository.api.repository_url
}

output "frontend_bucket" {
  description = "S3 bucket to upload frontend/dist into."
  value       = aws_s3_bucket.frontend.bucket
}

output "cloudfront_distribution_id" {
  description = "Needed to clear CloudFront's cache after uploading a new frontend."
  value       = aws_cloudfront_distribution.site.id
}

output "lambda_function_name" {
  description = "For reading logs: aws logs tail /aws/lambda/<this> --follow"
  value       = aws_lambda_function.api.function_name
}

output "feedback_table" {
  description = "DynamoDB table holding student feedback."
  value       = aws_dynamodb_table.feedback.name
}

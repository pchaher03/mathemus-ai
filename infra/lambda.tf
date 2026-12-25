# The FastAPI backend, running as a Lambda function from your Docker image.
# The AWS Lambda Web Adapter inside the image turns Lambda requests into normal HTTP
# requests to uvicorn, so main.py doesn't need to know it's on Lambda.

locals {
  function_name     = "${var.project}-api"
  bedrock_model_arn = "arn:aws:bedrock:${var.region}::foundation-model/${var.bedrock_model_id}"
}

# --- Shared secret between CloudFront and Lambda -----------------------------------
# CloudFront adds this header to every API request; the backend refuses requests without it.
# That way nobody can skip CloudFront (and its WAF rate limit) by calling the Lambda URL directly.
resource "random_password" "origin_secret" {
  length  = 40
  special = false
}

# --- Logs ------------------------------------------------------------------------------
resource "aws_cloudwatch_log_group" "api" {
  name              = "/aws/lambda/${local.function_name}"
  retention_in_days = 14
}

# --- IAM role: what the Python code is allowed to do -------------------------------------
data "aws_iam_policy_document" "lambda_assume" {
  statement {
    actions = ["sts:AssumeRole"]
    principals {
      type        = "Service"
      identifiers = ["lambda.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "api" {
  name               = "${local.function_name}-role"
  assume_role_policy = data.aws_iam_policy_document.lambda_assume.json
}

# Least privilege: write its own logs, call ONE model, write to ONE table. Nothing else.
data "aws_iam_policy_document" "api" {
  statement {
    sid       = "Logs"
    actions   = ["logs:CreateLogStream", "logs:PutLogEvents"]
    resources = ["${aws_cloudwatch_log_group.api.arn}:*"]
  }

  statement {
    sid       = "OneBedrockModel"
    actions   = ["bedrock:InvokeModel"] # the Converse API uses this permission too
    resources = [local.bedrock_model_arn]
  }

  statement {
    sid       = "WriteFeedback"
    actions   = ["dynamodb:PutItem"]
    resources = [aws_dynamodb_table.feedback.arn]
  }
}

resource "aws_iam_role_policy" "api" {
  name   = "${local.function_name}-policy"
  role   = aws_iam_role.api.id
  policy = data.aws_iam_policy_document.api.json
}

# --- The function --------------------------------------------------------------------------
resource "aws_lambda_function" "api" {
  function_name = local.function_name
  role          = aws_iam_role.api.arn
  package_type  = "Image"
  image_uri     = "${aws_ecr_repository.api.repository_url}:${var.image_tag}"
  architectures = ["x86_64"] # matches `docker build --platform linux/amd64`

  memory_size = var.lambda_memory_mb
  timeout     = 60 # seconds; CloudFront waits at most 60 s too

  # The "max instances" cap. -1 = no reservation (see variables.tf).
  reserved_concurrent_executions = var.api_max_concurrency

  environment {
    variables = {
      # Read by the Lambda Web Adapter
      AWS_LWA_PORT                 = "8000"
      AWS_LWA_READINESS_CHECK_PATH = "/health"

      # Read by the app (see Part 2 of AWS-DEPLOY-STEPS-v2.md)
      LLM_PROVIDER       = "bedrock"
      MODEL              = var.bedrock_model_id # settings.MODEL; bedrock_client sends it as modelId
      BEDROCK_MAX_TOKENS = tostring(var.bedrock_max_tokens)
      FEEDBACK_TABLE     = aws_dynamodb_table.feedback.name
      ORIGIN_SECRET      = random_password.origin_secret.result
      # CORS_ORIGINS is not needed: the site and the API share one CloudFront address.
    }
  }

  logging_config {
    log_format = "Text"
    log_group  = aws_cloudwatch_log_group.api.name
  }

  depends_on = [aws_iam_role_policy.api]
}

# --- A public HTTPS address for the function (only CloudFront should use it) ------------------
resource "aws_lambda_function_url" "api" {
  function_name      = aws_lambda_function.api.function_name
  authorization_type = "NONE" # protection is the origin secret header + WAF in front
}

# Since Oct 2025, a public function URL needs BOTH of these permissions.
resource "aws_lambda_permission" "url_invoke_url" {
  statement_id           = "AllowPublicFunctionUrl"
  action                 = "lambda:InvokeFunctionUrl"
  function_name          = aws_lambda_function.api.function_name
  principal              = "*"
  function_url_auth_type = "NONE"
}

resource "aws_lambda_permission" "url_invoke_function" {
  statement_id             = "AllowInvokeViaFunctionUrl"
  action                   = "lambda:InvokeFunction"
  function_name            = aws_lambda_function.api.function_name
  principal                = "*"
  invoked_via_function_url = true
}

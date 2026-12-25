# Inputs. Defaults are set for the Mathemus AI prototype; you only have to set alert_email
# (in terraform.tfvars, which is git-ignored).

variable "project" {
  description = "Short name used as a prefix for every resource."
  type        = string
  default     = "mathemus-ai"
}

variable "region" {
  description = "AWS region for everything. Qwen3 32B on Bedrock is available in us-east-1."
  type        = string
  default     = "us-east-1"
}

variable "alert_email" {
  description = "Where the budget alert emails go."
  type        = string
}

variable "monthly_budget_usd" {
  description = "Monthly budget. You get an email at 80% (forecast) and 100% (actual)."
  type        = number
  default     = 20
}

# --- Backend (Lambda) ---------------------------------------------------------

variable "image_tag" {
  description = "Which image tag in ECR the Lambda runs. Bump it (v2, v3...) each time you push new backend code."
  type        = string
  default     = "v1"
}

variable "api_max_concurrency" {
  description = <<-EOT
    Most Lambda copies that can run at once (the "max instances" cap). Each copy answers one
    request at a time. Use -1 for "no reservation" if your account's concurrency limit is only 10
    (new accounts); then the account limit itself is the cap.
  EOT
  type        = number
  default     = 5
}

variable "lambda_memory_mb" {
  description = "Memory for the backend. Lambda gives more CPU with more memory; SymPy likes CPU."
  type        = number
  default     = 1024
}

# --- Bedrock ------------------------------------------------------------------

variable "bedrock_model_id" {
  description = "Bedrock model ID. Qwen3 32B is in-region only (no cross-region profile), so this is a plain model ID."
  type        = string
  default     = "qwen.qwen3-32b-v1:0"
}

variable "bedrock_max_tokens" {
  description = "Cap on output tokens per reply (cost limit)."
  type        = number
  default     = 400
}

# --- WAF rate limits ------------------------------------------------------------

variable "chat_requests_per_5min" {
  description = "Max POST /chat requests per IP address per 5 minutes. Above it the IP gets HTTP 429."
  type        = number
  default     = 60
}

variable "feedback_requests_per_5min" {
  description = "Max /feedback requests per IP address per 5 minutes."
  type        = number
  default     = 30
}

# AWS WAF in front of CloudFront: limits how often one IP address can call the API.
# Above the limit, that IP gets HTTP 429 until its rate drops (checked over a 5-minute window).
# A CloudFront WAF must live in us-east-1 (which is our region anyway).

locals {
  rate_rules = {
    chat     = { priority = 1, path = "/chat", limit = var.chat_requests_per_5min }
    feedback = { priority = 2, path = "/feedback", limit = var.feedback_requests_per_5min }
  }
}

resource "aws_wafv2_web_acl" "site" {
  name  = "${var.project}-site"
  scope = "CLOUDFRONT"

  default_action {
    allow {}
  }

  dynamic "rule" {
    for_each = local.rate_rules
    content {
      name     = "${rule.key}-rate-limit"
      priority = rule.value.priority

      action {
        block {
          custom_response {
            response_code = 429
          }
        }
      }

      statement {
        rate_based_statement {
          limit                 = rule.value.limit
          evaluation_window_sec = 300
          aggregate_key_type    = "IP"

          scope_down_statement {
            byte_match_statement {
              search_string         = rule.value.path
              positional_constraint = "STARTS_WITH"
              field_to_match {
                uri_path {}
              }
              text_transformation {
                priority = 0
                type     = "NONE"
              }
            }
          }
        }
      }

      visibility_config {
        cloudwatch_metrics_enabled = true
        metric_name                = "${var.project}-${rule.key}-rate-limit"
        sampled_requests_enabled   = true
      }
    }
  }

  visibility_config {
    cloudwatch_metrics_enabled = true
    metric_name                = "${var.project}-site"
    sampled_requests_enabled   = true
  }
}

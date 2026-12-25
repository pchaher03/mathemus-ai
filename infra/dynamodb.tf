# DynamoDB table for student feedback (replaces data/feedback_signals.jsonl,
# because Lambda's disk is read-only and wiped between runs).
# On-demand billing: you pay per write, $0 when nobody uses it.

resource "aws_dynamodb_table" "feedback" {
  name         = "${var.project}-feedback"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "id"

  attribute {
    name = "id"
    type = "S"
  }

  point_in_time_recovery {
    enabled = false # turn on later if the data becomes precious (small extra cost)
  }
}

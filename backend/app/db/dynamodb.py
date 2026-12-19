"""Placeholder database module for future AWS DynamoDB integration.

No AWS SDK calls are made during Task 1. In a later phase, this module will:
1. Initialize a boto3 DynamoDB resource using settings.aws_region.
2. Expose a helper to retrieve the table configured by settings.dynamodb_table_name.
3. Rely on standard AWS credential resolution (local AWS CLI profile or
   the Lambda IAM execution role) rather than hardcoded keys.
"""

from app.core.config import get_settings


def get_table_name() -> str:
    """Return the configured DynamoDB table name without connecting to AWS."""
    return get_settings().dynamodb_table_name

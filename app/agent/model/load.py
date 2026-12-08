import os

from strands.models.bedrock import BedrockModel

# Ergo is only reachable through an inference profile, never "amazon.ergo-1.0".
# Use "us.amazon.ergo-1.0" to keep inference in US Regions.
ERGO_MODEL_ID = os.environ.get("MODEL_ID", "global.amazon.ergo-1.0")


def load_model() -> BedrockModel:
    """Get Bedrock model client using IAM credentials."""
    # Ergo always reasons and spends part of the output budget on it, so keep
    # max_tokens at 8192 or more (per the Ergo model card).
    return BedrockModel(model_id=ERGO_MODEL_ID, max_tokens=8192)

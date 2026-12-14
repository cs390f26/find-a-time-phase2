import pytest
from unittest.mock import patch

from find_a_time.settings import ensure_settings


def test_production_settings():
    """Allow production configuration without a local endpoint."""

    environment = {
        "AWS_DEFAULT_REGION": "us-east-1",
        "FIND_A_TIME_TABLE_NAME": "FindATime",
    }

    with patch.dict("os.environ", environment, clear=True):
        with patch("find_a_time.settings.load_dotenv"):
            assert ensure_settings() == environment

def test_development_settings():
    """Preserve the local endpoint when configured."""

    environment = {
        "AWS_DEFAULT_REGION": "us-east-1",
        "FIND_A_TIME_TABLE_NAME": "FindATime",
        "DYNAMODB_ENDPOINT_URL": "http://localhost:8000",
    }

    with patch.dict("os.environ", environment, clear=True):
        with patch("find_a_time.settings.load_dotenv"):
            assert ensure_settings() == environment

def test_missing_required_settings():
    """Reject an incomplete configuration."""

    with patch.dict("os.environ", {}, clear=True):
        with patch("find_a_time.settings.load_dotenv"):
            with pytest.raises(RuntimeError, match="Missing required settings"):
                ensure_settings()

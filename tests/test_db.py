from botocore.exceptions import ClientError
from unittest.mock import Mock, patch

import pytest

from find_a_time.db import (
    FindATimeStorage,
    DatabaseUnavailableError,
)


def test_allocate_response_id_empty_database():
    """Start response identifiers at 1001."""

    with patch("find_a_time.db.boto3.resource"):
        storage = FindATimeStorage(
            table_name="FindATime",
            region_name="us-east-1",
        )

    storage._table = Mock()

    storage._table.get_item.return_value = {}

    storage._table.scan.return_value = {
        "Items": [],
    }

    storage._table.update_item.return_value = {
        "Attributes": {"last_response_id": 1001},
    }

    assert storage.allocate_response_id() == 1001

    storage._table.update_item.assert_called_once()

    arguments = storage._table.update_item.call_args.kwargs

    assert arguments["ExpressionAttributeValues"] == {
        ":initial": 1000,
        ":one": 1,
    }
def test_allocate_response_id_existing_responses():
    """Initialize the counter using existing response ids."""

    with patch("find_a_time.db.boto3.resource"):
        storage = FindATimeStorage(
            table_name="FindATime",
            region_name="us-east-1",
        )

    storage._table = Mock()

    storage._table.get_item.return_value = {}

    storage._table.scan.return_value = {
        "Items": [
            {"event_id": 2, "record_type": "EVENT"},
        ],
    }

    storage._table.query.return_value = {
        "Items": [
            {"response_id": 1001},
            {"response_id": 1004},
        ],
    }

    storage._table.update_item.return_value = {
        "Attributes": {"last_response_id": 1005},
    }

    assert storage.allocate_response_id() == 1005

    arguments = storage._table.update_item.call_args.kwargs

    assert arguments["ExpressionAttributeValues"] == {
        ":initial": 1004,
        ":one": 1,
    }
def test_allocate_response_id_existing_counter():
    """Increment an existing counter without scanning records."""

    with patch("find_a_time.db.boto3.resource"):
        storage = FindATimeStorage(
            table_name="FindATime",
            region_name="us-east-1",
        )

    storage._table = Mock()

    storage._table.get_item.return_value = {
        "Item": {
            "event_id": 0,
            "record_id": "COUNTER#RESPONSE",
            "last_response_id": 1005,
        },
    }

    storage._table.update_item.return_value = {
        "Attributes": {"last_response_id": 1006},
    }

    assert storage.allocate_response_id() == 1006

    storage._table.scan.assert_not_called()
    storage._table.query.assert_not_called()
    storage._table.update_item.assert_called_once()
def test_allocate_response_id_database_failure():
    """Handle a failed DynamoDB counter update."""

    with patch("find_a_time.db.boto3.resource"):
        storage = FindATimeStorage(
            table_name="FindATime",
            region_name="us-east-1",
        )

    storage._table = Mock()

    storage._table.get_item.return_value = {
        "Item": {
            "last_response_id": 1005,
        },
    }

    storage._table.update_item.side_effect = ClientError(
        {
            "Error": {
                "Code": "AccessDeniedException",
                "Message": "Access denied",
            },
        },
        "UpdateItem",
    )

    with pytest.raises(DatabaseUnavailableError):
        storage.allocate_response_id()

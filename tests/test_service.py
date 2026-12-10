"""Tests for Find a Time business logic."""
from unittest.mock import Mock, patch

import pytest

from find_a_time.db import (
    DatabaseUnavailableError,
    DuplicateRecordError,
)

from find_a_time.service import (
    FindATimeService,
    ValidationError,
)


def test_get_results_aggregates_responses(storage):
    service = FindATimeService(storage)

    results = service.get_results(2)

    assert results["event_name"] == "CS 390 Study Group"
    assert results["creator_name"] == "Joshua"
    assert results["response_count"] == 3

    assert results["results"][0]["available_count"] == 2
    assert results["results"][0]["participants"] == [
        "Clannys",
        "Alex",
    ]

    assert results["results"][1]["available_count"] == 1
    assert results["results"][1]["participants"] == [
        "Alex",
    ]

    assert results["none_available"] == ["Diego"]


def test_create_event_rejects_too_few_times(storage):
    service = FindATimeService(storage)

    with pytest.raises(ValidationError) as exc:
        service.create_event(
            "Test Event",
            "Clay",
            [
                "2026-10-25T14:00:00-04:00",
            ],
        )

    assert exc.value.code == "INVALID_TIME_SLOT_COUNT"


def test_submit_availability_rejects_unknown_slot(storage):
    service = FindATimeService(storage)

    with pytest.raises(ValidationError) as exc:
        service.submit_availability(
            2,
            "Clay",
            [999],
        )

    assert exc.value.code == "SLOT_NOT_IN_EVENT"


def test_submit_empty_availability_is_valid(storage):
    service = FindATimeService(storage)

    result = service.submit_availability(
        2,
        "No Times User",
        [],
    )

    assert result["message"] == "Availability submitted"

    saved_response = storage.responses[-1]

    assert saved_response["participant_name"] == "No Times User"
    assert saved_response["selected_slot_ids"] == []

def test_create_event_retries_on_duplicate():
    """Retry event creation when an ID already exists."""

    storage = Mock()
    service = FindATimeService(storage)

    storage.list_events.side_effect = [
        [],
        [{"event_id": 1, "time_slots": []}],
    ]

    storage.save_event.side_effect = [
        DuplicateRecordError("Record already exists."),
        None,
    ]

    result = service.create_event(
        "Test Event",
        "Clay",
        [
            "2026-10-25T14:00:00-04:00",
            "2026-10-25T15:00:00-04:00",
        ],
    )

    assert result["event_id"] == 2
    assert storage.save_event.call_count == 2
def test_create_event_exhausts_retries():
    """Stop retrying after ten unsuccessful attempts."""

    storage = Mock()
    service = FindATimeService(storage)

    storage.list_events.return_value = []

    storage.save_event.side_effect = DuplicateRecordError(
        "Record already exists."
    )

    with pytest.raises(DatabaseUnavailableError):
        service.create_event(
            "Test Event",
            "Clay",
            [
                "2026-10-25T14:00:00-04:00",
                "2026-10-25T15:00:00-04:00",
            ],
        )

    assert storage.save_event.call_count == 10

def test_submit_availability_retries_on_duplicate(storage):
    """Retry availability submission after an ID collision."""

    service = FindATimeService(storage)

    with patch.object(service, "_next_response_id",
                      side_effect=[1004, 1005]):
        with patch.object(storage, "save_response") as save:
            save.side_effect = [
                DuplicateRecordError("Record already exists."),
                None,
            ]

            result = service.submit_availability(2, "Clay", [])

            assert result["response_id"] == 1005
            assert save.call_count == 2

def test_submit_availability_exhausts_retries(storage):
    """Stop retrying after ten unsuccessful response writes."""

    service = FindATimeService(storage)

    with patch.object(storage, "save_response") as save:
        save.side_effect = DuplicateRecordError(
            "Record already exists."
        )

        with pytest.raises(DatabaseUnavailableError):
            service.submit_availability(2, "Clay", [])

        assert save.call_count == 10

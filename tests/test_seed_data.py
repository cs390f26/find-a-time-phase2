import pytest
from unittest.mock import patch

import scripts.seed_data as script


def test_seed_data_rejects_missing_endpoint():
    """Prevent sample data from being seeded into production."""

    with patch.object(script, "ensure_settings", return_value={}):
        with patch.object(script, "FindATimeStorage") as storage:
            with pytest.raises(SystemExit) as exc:
                script.main()

            assert exc.value.code == 1
            storage.assert_not_called()

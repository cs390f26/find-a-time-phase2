import pytest
from unittest.mock import patch

import scripts.create_table as script


def test_create_table_rejects_missing_endpoint():
    """Restrict table creation to local development."""

    with patch.object(script, "ensure_settings", return_value={}):
        with patch.object(script, "get_dynamodb") as connect:
            with pytest.raises(RuntimeError, match="restricted"):
                script.create_table()

            connect.assert_not_called()

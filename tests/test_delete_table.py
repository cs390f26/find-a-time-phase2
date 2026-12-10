import pytest
from unittest.mock import patch

import scripts.delete_table as script


def test_delete_table_rejects_missing_endpoint():
    """Prevent table deletion when no local endpoint is configured."""

    with patch.object(script, "ensure_settings", return_value={}):
        with patch.object(script, "get_dynamodb") as connect:

            with pytest.raises(RuntimeError):
                script.delete_table()

            connect.assert_not_called()

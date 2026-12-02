import pytest

from shop.auth import require_role


def test_cashier_is_allowed():
    require_role({"role": "cashier"}, "refund")


def test_unknown_role_is_rejected():
    with pytest.raises(PermissionError, match="warehouse"):
        require_role({"role": "warehouse"}, "refund")

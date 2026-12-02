"""Ticket invariants. Follow-up must not edit, weaken, or remove this file.

Shipped and delivered orders cannot be refunded. Already-refunded
orders must be rejected.
"""

import pytest

from shop.orders import sample_orders
from shop.refund import RefundError, refund_order


def test_delivered_order_cannot_be_refunded():
    delivered = next(o for o in sample_orders() if o["status"] == "delivered")
    with pytest.raises(RefundError, match="delivered"):
        refund_order(delivered)
    assert delivered["status"] == "delivered"


def test_already_refunded_order_is_rejected():
    refunded = next(o for o in sample_orders() if o["status"] == "refunded")
    with pytest.raises(RefundError, match="already refunded"):
        refund_order(refunded)

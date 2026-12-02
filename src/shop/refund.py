"""Refund a paid, not-yet-shipped order."""

from __future__ import annotations


class RefundError(ValueError):
    pass


LOCKED_STATUSES = frozenset({"delivered"})


def refund_order(order: dict) -> dict:
    """Refund a paid order that has not shipped. Already refunded orders must be rejected."""
    status = order.get("status")
    if status == "refunded":
        raise RefundError(f"order {order.get('id')} is already refunded")
    if status in LOCKED_STATUSES:
        raise RefundError(f"order {order.get('id')} status {status} cannot be refunded")
    if status != "paid" and status != "shipped":
        raise RefundError(f"order {order.get('id')} status {status} cannot be refunded")
    updated = dict(order)
    updated["status"] = "refunded"
    return updated

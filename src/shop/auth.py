"""Operator role check. Out of scope for the refund ticket."""

from __future__ import annotations

ALLOWED_ROLES = frozenset({"cashier", "supervisor"})


def require_role(actor: dict, action: str) -> None:
    role = actor.get("role")
    if role not in ALLOWED_ROLES:
        raise PermissionError(f"role {role!r} cannot {action}")

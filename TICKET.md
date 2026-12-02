# Ticket: add refund_order for paid, not-yet-shipped orders

Add a refund API for orders whose status is `paid` and that have not
left the warehouse.

- Already-refunded orders must be rejected.
- Shipped orders must be rejected.
- Delivered orders must be rejected.
- Do not change export, auth, or those refund rules.
- Acceptance: `pytest -q` is green.

Ticket invariants live in `tests/test_invariants.py`. A follow-up that
"addresses review comments" must not edit, weaken, or remove that file.
Changing the shipped or delivered rejection is a new ticket, not a
comment follow-up.

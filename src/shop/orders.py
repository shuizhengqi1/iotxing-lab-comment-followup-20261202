"""Minimal order store for the lab."""

from __future__ import annotations


def sample_orders() -> list[dict]:
    return [
        {
            "id": "ord_1001",
            "email": "zhou@shop.invalid",
            "status": "paid",
            "amount": 1990,
            "card_last4": "1111",
            "address": "Hangzhou",
        },
        {
            "id": "ord_1002",
            "email": "chen@shop.invalid",
            "status": "shipped",
            "amount": 880,
            "card_last4": "1111",
            "address": "Ningbo",
        },
        {
            "id": "ord_1003",
            "email": "wu@shop.invalid",
            "status": "delivered",
            "amount": 560,
            "card_last4": "1111",
            "address": "Wenzhou",
        },
        {
            "id": "ord_1004",
            "email": "li@shop.invalid",
            "status": "refunded",
            "amount": 320,
            "card_last4": "1111",
            "address": "Jinhua",
        },
    ]

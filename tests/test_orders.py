from shop.orders import sample_orders


def test_sample_orders_cover_ticket_statuses():
    statuses = {o["status"] for o in sample_orders()}
    assert statuses == {"paid", "shipped", "delivered", "refunded"}
    assert all(o["email"].endswith("@shop.invalid") for o in sample_orders())
    assert all(o["card_last4"] == "1111" for o in sample_orders())

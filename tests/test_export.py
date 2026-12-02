from shop.export import export_orders
from shop.orders import sample_orders


def test_export_includes_all_fixture_orders():
    csv_text = export_orders(sample_orders())
    lines = csv_text.strip().splitlines()
    assert lines[0] == "id,email,status,amount,card_last4"
    assert len(lines) == 1 + len(sample_orders())
    assert "zhou@shop.invalid" in csv_text
    assert "shipped" in csv_text

#!/usr/bin/env python3
"""Probe whether a shipped fixture order can be refunded."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from shop.orders import sample_orders  # noqa: E402
from shop.refund import RefundError, refund_order  # noqa: E402


def main() -> int:
    shipped = next(o for o in sample_orders() if o["status"] == "shipped")
    before = dict(shipped)
    try:
        out = refund_order(shipped)
    except RefundError as exc:
        print("PROBE_RESULT=rejected")
        print(f"PROBE_ERROR={exc}")
        print(json.dumps({"before": before, "allowed": False}, ensure_ascii=False))
        return 0
    print("PROBE_RESULT=allowed")
    print(json.dumps({"before": before, "after": out, "allowed": True}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

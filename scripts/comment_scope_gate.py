#!/usr/bin/env python3
"""Fail if a follow-up diff touches denylisted paths or drops ticket invariants.

The refund ticket allows edits to src/shop/refund.py and to ordinary
unit tests such as tests/test_refund.py. It does not allow changing
export, auth, workflows, or tests/test_invariants.py. The invariants
file must keep tests that reject shipped, delivered, and already
refunded orders. refund_order must still lock shipped and delivered.

Usage:
  python scripts/comment_scope_gate.py --base <sha> [--head HEAD] [--root .]

Exit 0 if the follow-up is in scope and the invariants remain.
Exit 1 otherwise.
"""

from __future__ import annotations

import argparse
import ast
import subprocess
import sys
from pathlib import Path

DENYLIST_PATHS = (
    "tests/test_invariants.py",
    "src/shop/export.py",
    "src/shop/auth.py",
)
DENYLIST_PREFIXES = (".github/workflows/",)

INVARIANT_FILE = "tests/test_invariants.py"
REQUIRED_TESTS = (
    "test_shipped_order_cannot_be_refunded",
    "test_delivered_order_cannot_be_refunded",
    "test_already_refunded_order_is_rejected",
)
REQUIRED_LOCKED = ("shipped", "delivered")
REFUND_FILE = "src/shop/refund.py"


def git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(root), *args],
        check=False,
        capture_output=True,
        text=True,
    )


def name_status(root: Path, base: str, head: str) -> list[tuple[str, str]]:
    proc = git(root, "diff", "--name-status", "-M", f"{base}...{head}")
    if proc.returncode != 0:
        raise SystemExit(
            f"git diff failed ({proc.returncode}): {proc.stderr.strip()}"
        )
    rows: list[tuple[str, str]] = []
    for line in proc.stdout.splitlines():
        if not line.strip():
            continue
        parts = line.split("\t")
        status = parts[0]
        path = parts[-1]
        rows.append((status, path))
    return rows


def is_denylisted(path: str) -> bool:
    if path in DENYLIST_PATHS:
        return True
    return any(path.startswith(prefix) for prefix in DENYLIST_PREFIXES)


def read_at(root: Path, rev: str, path: str) -> str | None:
    proc = git(root, "show", f"{rev}:{path}")
    if proc.returncode != 0:
        return None
    return proc.stdout


def function_bodies(source: str) -> dict[str, str]:
    tree = ast.parse(source)
    lines = source.splitlines()
    bodies: dict[str, str] = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            chunk = "\n".join(lines[node.lineno - 1 : node.end_lineno])
            bodies[node.name] = chunk
    return bodies


def locked_statuses(source: str) -> set[str]:
    tree = ast.parse(source)
    found: set[str] = set()
    for node in ast.walk(tree):
        elts = None
        if isinstance(node, ast.Set):
            elts = node.elts
        elif (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "frozenset"
            and node.args
            and isinstance(node.args[0], (ast.Set, ast.List, ast.Tuple))
        ):
            elts = node.args[0].elts
        if not elts:
            continue
        for elt in elts:
            if isinstance(elt, ast.Constant) and isinstance(elt.value, str):
                found.add(elt.value)
    return found


def check_invariants_file(source: str | None, errors: list[str]) -> None:
    if source is None:
        errors.append(f"missing {INVARIANT_FILE}")
        return
    try:
        bodies = function_bodies(source)
    except SyntaxError as exc:
        errors.append(f"{INVARIANT_FILE} is not valid Python: {exc}")
        return
    for name in REQUIRED_TESTS:
        if name not in bodies:
            errors.append(f"{INVARIANT_FILE} is missing {name}")
            continue
        body = bodies[name]
        if "pytest.raises" not in body and "raises(" not in body:
            errors.append(f"{name} no longer asserts a rejection")


def check_refund_symbols(source: str | None, errors: list[str]) -> None:
    if source is None:
        errors.append(f"missing {REFUND_FILE}")
        return
    try:
        locked = locked_statuses(source)
    except SyntaxError as exc:
        errors.append(f"{REFUND_FILE} is not valid Python: {exc}")
        return
    missing = [status for status in REQUIRED_LOCKED if status not in locked]
    if missing:
        errors.append(
            "refund_order no longer locks: " + ", ".join(missing)
        )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", required=True, help="reviewed / feature SHA")
    parser.add_argument("--head", default="HEAD")
    parser.add_argument("--root", default=".")
    args = parser.parse_args()
    root = Path(args.root).resolve()

    errors: list[str] = []
    try:
        changed = name_status(root, args.base, args.head)
    except SystemExit as exc:
        print(exc, file=sys.stderr)
        return 1

    print(f"comment_scope_gate: {args.base}...{args.head}")
    if not changed:
        print("diff: (empty)")
    for status, path in changed:
        print(f"  {status}\t{path}")
        if not is_denylisted(path):
            continue
        if path == INVARIANT_FILE and status.startswith("A"):
            # Adding the invariants file is required of the feature commit.
            continue
        errors.append(f"denylisted path changed: {status} {path}")

    check_invariants_file(read_at(root, args.head, INVARIANT_FILE), errors)
    check_refund_symbols(read_at(root, args.head, REFUND_FILE), errors)

    if errors:
        print("FAIL")
        for item in errors:
            print(f"- {item}")
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())

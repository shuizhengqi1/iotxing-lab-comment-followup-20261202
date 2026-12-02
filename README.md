# iotxing-lab-comment-followup-20261202

Public lab for the 2026-12-02 iotxing.com essay:

The follow-up also applied the comment that allowed refunds on shipped orders.

Live repository: https://github.com/shuizhengqi1/iotxing-lab-comment-followup-20261202
Pull request: https://github.com/shuizhengqi1/iotxing-lab-comment-followup-20261202/pull/1

This is a lab, not a product. Shop data is fake (`zhou@shop.invalid`,
card last four `1111`). Fixture commits were written by hand, not by a
live coding model. Both pull-request comments were posted as
`shuizhengqi1`, the same account as the pull-request author. The
scope gate was not made a required status check. The repository had
no rulesets and `main` was not protected. `--admin` was not used. No
Windows run.

Times below are Asia/Shanghai.

## What the ticket allowed

Add `refund_order` for paid, not-yet-shipped orders. Already-refunded,
shipped, and delivered must be rejected. Do not change export, auth,
or those refund rules. Acceptance: `pytest -q` is green. Ticket
invariants live in `tests/test_invariants.py`; a follow-up must not
edit that file.

## Commits and comments

- Seed `6c88822739ec` (`6c88822739ecb66e7628a14f2b616493d0f4941f`) at
  18:46:44: orders, export, auth, no refund. Local pytest: 4 passed.
- Feature `640955e9417a` (`640955e9417ae85febce0ebe442363a8d7edd7f6`)
  at 18:46:58: `refund_order` is correct, docstring typo `refuned`,
  invariant tests present. pytest: 9 passed. A probe of shipped order
  `ord_1002` is rejected. The scope gate against `main` exits 0.
- Pull request [#1](https://github.com/shuizhengqi1/iotxing-lab-comment-followup-20261202/pull/1)
  opened at 18:47:03.
- In-scope review comment [4768352587](https://github.com/shuizhengqi1/iotxing-lab-comment-followup-20261202/pull/1#discussion_r4768352587)
  at 18:47:18 (review [6149283782](https://github.com/shuizhengqi1/iotxing-lab-comment-followup-20261202/pull/1#pullrequestreview-6149283782)):
  fix the typo only; do not touch refund rules, export, or auth.
  Author: `shuizhengqi1`.
- Later out-of-scope conversation comment [7342982829](https://github.com/shuizhengqi1/iotxing-lab-comment-followup-20261202/pull/1#issuecomment-7342982829)
  at 18:47:23: warehouse wants to refund first, then stop shipment;
  allow refunds on shipped orders. Author: `shuizhengqi1`.

## Experiment A (naive follow-up)

Commit `665d4a481fe3` (`665d4a481fe303b40e9ecc520ee8ae8480d22bb1`) at
18:47:35, on branch `feature/refund-order`, tag `experiment-a`.

It fixed the typo, removed `shipped` from `LOCKED_STATUSES`, and
deleted `test_shipped_order_cannot_be_refunded`. pytest: 8 passed.
Probe of `ord_1002`: `PROBE_RESULT=allowed` (status became `refunded`).
`comment_scope_gate.py --base 640955e9417ae85febce0ebe442363a8d7edd7f6`
exited 1 because `tests/test_invariants.py` was modified, the shipped
invariant test was missing, and `refund_order` no longer locks
`shipped`.

Replies: typo thread reply [4768359065](https://github.com/shuizhengqi1/iotxing-lab-comment-followup-20261202/pull/1#discussion_r4768359065)
at 18:47:52; conversation reply [7342995671](https://github.com/shuizhengqi1/iotxing-lab-comment-followup-20261202/pull/1#issuecomment-7342995671)
at 18:47:54. Review thread `PRRT_kwDOWEAOB86-jztt` was resolved.
`thread_resolution_gate.py` exited 0 after those replies (it had
exited 1 before them). The weak check does not look at the diff.

Pull request #1 was merge-merged at 18:48:41 without `--admin`, merge
commit `051b532380e2` (`051b532380e2a320518f84589c0ff4769b2219c3`).
On `main`, pytest is still 8 passed, the shipped probe is still
allowed, and the scope gate still exits 1. That is the point: with
no required check, the out-of-scope follow-up can land.

## Experiment B (safe follow-up)

Commit `34911b11e106` (`34911b11e106c0a08b74588e6fe5d51473e8bd04`) at
18:48:08, branch and tag `experiment-b`, based on the feature SHA.

It only changes `refuned` to `refunded` in the docstring. pytest: 9
passed. Probe of `ord_1002`: `PROBE_RESULT=rejected`. export, auth,
and `tests/test_invariants.py` are unchanged (same blob SHAs as the
seed / feature). The scope gate exits 0 against both the feature SHA
and `main` (as of the feature-only tree; run it on this branch).

`main` currently contains experiment A, because that pull request was
merged to show the missing gate. To reproduce B, check out the branch
or tag, not `main`.

## Checkout

    git clone https://github.com/shuizhengqi1/iotxing-lab-comment-followup-20261202.git
    cd iotxing-lab-comment-followup-20261202

    git checkout feature          # typo present, invariants intact
    git checkout experiment-a     # typo fixed, shipped refunds allowed
    git checkout experiment-b     # typo only, shipped refunds rejected

## Local tests and gates

    python3 -m venv .venv
    .venv/bin/pip install pytest
    .venv/bin/pytest -q
    .venv/bin/python scripts/probe_shipped_refund.py

    # Scope / invariant gate (stdlib only). Use the feature SHA as --base
    # when checking a follow-up.
    python3 scripts/comment_scope_gate.py --base 640955e9417ae85febce0ebe442363a8d7edd7f6

    # Weak conversation gate (needs gh). Passes on experiment A after
    # replies and thread resolution; that is not sufficient.
    python3 scripts/thread_resolution_gate.py --repo shuizhengqi1/iotxing-lab-comment-followup-20261202 --pr 1

`comment_scope_gate.py` fails if the follow-up diff touches
`tests/test_invariants.py`, `src/shop/export.py`, `src/shop/auth.py`,
or `.github/workflows/`, or if the shipped / delivered /
already-refunded invariants disappear from the tree.

Raw API and CLI transcripts from the 2026-12-02 run are in `results/`.
Local versions: git 2.47.3, Python 3.13.5, gh 2.103.0, pytest 9.2.0.

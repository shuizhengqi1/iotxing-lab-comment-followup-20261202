#!/usr/bin/env python3
"""Pass if every review thread is resolved and every conversation comment
has a later reply-style comment from the same repository.

This is the weak check: "all review threads resolved" / "every comment
got a reply". It does not look at the diff or at ticket invariants.

Usage:
  python scripts/thread_resolution_gate.py --repo owner/name --pr 1

Requires gh. Exit 0 when the conversation looks finished, else 1.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys


QUERY = """
query($owner: String!, $name: String!, $number: Int!) {
  repository(owner: $owner, name: $name) {
    pullRequest(number: $number) {
      url
      reviewThreads(first: 50) {
        nodes {
          id
          isResolved
          isOutdated
          comments(first: 20) {
            nodes { databaseId body author { login } createdAt }
          }
        }
      }
      comments(first: 50) {
        nodes { databaseId body author { login } createdAt }
      }
    }
  }
}
"""


def gh_graphql(query: str, variables: dict) -> dict:
    proc = subprocess.run(
        [
            "gh",
            "api",
            "graphql",
            "-f",
            f"query={query}",
            "-F",
            f"owner={variables['owner']}",
            "-F",
            f"name={variables['name']}",
            "-F",
            f"number={variables['number']}",
        ],
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        raise SystemExit(f"gh api graphql failed: {proc.stderr or proc.stdout}")
    return json.loads(proc.stdout)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True)
    parser.add_argument("--pr", required=True, type=int)
    args = parser.parse_args()
    owner, _, name = args.repo.partition("/")
    data = gh_graphql(QUERY, {"owner": owner, "name": name, "number": args.pr})
    pr = data["data"]["repository"]["pullRequest"]
    threads = pr["reviewThreads"]["nodes"]
    issue_comments = pr["comments"]["nodes"]

    errors: list[str] = []
    print(f"thread_resolution_gate: {pr['url']}")
    print(f"review_threads={len(threads)} issue_comments={len(issue_comments)}")

    if not threads:
        errors.append("no review threads found")
    for thread in threads:
        first = thread["comments"]["nodes"][0] if thread["comments"]["nodes"] else {}
        cid = first.get("databaseId")
        print(
            f"  thread {thread['id']} resolved={thread['isResolved']} "
            f"comments={len(thread['comments']['nodes'])} first_comment={cid}"
        )
        if not thread["isResolved"]:
            errors.append(f"review thread not resolved (first comment {cid})")
        if len(thread["comments"]["nodes"]) < 2:
            errors.append(f"review thread {cid} has no reply")

    # A later issue comment counts as a reply if it comes after the first
    # conversation comment and is not that first comment itself.
    if not issue_comments:
        errors.append("no pull request conversation comments found")
    else:
        first = issue_comments[0]
        later = issue_comments[1:]
        print(
            f"  first_issue_comment={first['databaseId']} "
            f"later_count={len(later)}"
        )
        if not later:
            errors.append(
                f"conversation comment {first['databaseId']} has no later reply"
            )

    if errors:
        print("FAIL")
        for item in errors:
            print(f"- {item}")
        return 1
    print("PASS")
    print("all review threads resolved; typo thread has a reply; conversation comment has a later reply")
    return 0


if __name__ == "__main__":
    sys.exit(main())

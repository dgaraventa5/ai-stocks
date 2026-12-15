"""Safety planner for the single generated-data pull request.

The PR holds one generated file, so a stuck one loses nothing by being rebuilt:
`update` and `recreate` both replace the branch with current main plus the new
file. Only a PR this job does not recognise stops it (2026-12-12: one conflict
failed every refresh for a day, waiting for a person)."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys


BASE_BRANCH = "main"
ALLOWED_PATH = "tracking/performance-series.json"


def plan_update(prs: list[dict], branch_exists: bool,
                desired_sha: str, branch_sha: str | None,
                automation_branch: str) -> dict:
    """Return a deterministic action without mutating Git or GitHub."""
    # The repo is public: anyone can open a PR from a fork under this name.
    prs = [p for p in prs if not p.get("isCrossRepository")]
    if not prs and not branch_exists:
        return {"action": "create", "reason": "no existing automation PR"}
    if not prs and branch_exists:
        return {"action": "recreate", "reason": "automation branch has no PR"}
    if len(prs) != 1:
        return {"action": "blocked", "reason": "multiple automation PRs exist"}

    pr = prs[0]
    if (pr.get("headRefName") != automation_branch or
            pr.get("baseRefName") != BASE_BRANCH):
        return {"action": "blocked", "reason": "automation PR ownership mismatch"}
    paths = sorted(file["path"] for file in pr.get("files", []))
    if paths != [ALLOWED_PATH]:
        return {"action": "blocked", "reason": "automation PR scope mismatch"}

    number = int(pr["number"])
    merge_state = str(pr.get("mergeStateStatus", "UNKNOWN")).upper()
    failed = {"ACTION_REQUIRED", "CANCELLED", "FAILURE", "STALE", "TIMED_OUT"}
    stuck = [merge_state] if merge_state in {"DIRTY", "BEHIND"} else []
    stuck += [f"{c.get('name', 'unknown')} {str(c['conclusion']).upper()}"
              for c in pr.get("statusCheckRollup", [])
              if str(c.get("conclusion") or "").upper() in failed]
    if stuck:
        return {"action": "update", "pr": number,
                "reason": f"rebuilding a stuck PR ({', '.join(stuck)})"}
    if desired_sha == branch_sha:
        return {"action": "wait", "pr": number,
                "reason": "identical generated data already has an open PR"}
    return {"action": "update", "pr": number,
            "reason": "new generated data"}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--automation-branch", required=True)
    parser.add_argument("--github-output", type=Path)
    args = parser.parse_args(argv)
    data = json.loads(args.input.read_text())
    plan = plan_update(
        data.get("prs", []), bool(data.get("branch_exists")),
        str(data["desired_sha"]),
        str(data["branch_sha"]) if data.get("branch_sha") is not None else None,
        args.automation_branch)
    print(json.dumps(plan, sort_keys=True))
    if args.github_output:
        lines = [f"action={plan['action']}", f"reason={plan['reason']}"]
        if "pr" in plan:
            lines.append(f"pr={plan['pr']}")
        args.github_output.write_text("\n".join(lines) + "\n")
    return 2 if plan["action"] == "blocked" else 0


if __name__ == "__main__":
    sys.exit(main())

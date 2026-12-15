import json

import generated_data_pr as gdp


AUTOMATION_BRANCH = "automation/performance-series-v2"


def _pr(**overrides):
    base = {
        "number": 80,
        "headRefName": AUTOMATION_BRANCH,
        "baseRefName": "main",
        "mergeStateStatus": "CLEAN",
        "files": [{"path": "tracking/performance-series.json"}],
        "statusCheckRollup": [],
    }
    base.update(overrides)
    return base


def test_plan_create_when_no_branch_or_pr_exists():
    plan = gdp.plan_update([], branch_exists=False,
                           desired_sha="new", branch_sha=None,
                           automation_branch=AUTOMATION_BRANCH)
    assert plan == {"action": "create", "reason": "no existing automation PR"}


def test_plan_uses_the_configured_automation_branch():
    accepted = gdp.plan_update([_pr()], True, "same", "same",
                               automation_branch=AUTOMATION_BRANCH)
    rejected = gdp.plan_update([_pr()], True, "same", "same",
                               automation_branch="automation/other")

    assert accepted["action"] == "wait"
    assert rejected == {
        "action": "blocked",
        "reason": "automation PR ownership mismatch",
    }


def _plan(pr, desired="new", branch="old"):
    return gdp.plan_update([pr], True, desired_sha=desired, branch_sha=branch,
                           automation_branch=AUTOMATION_BRANCH)


def test_a_stuck_pr_is_rebuilt_from_main_not_left_for_a_person():
    # 2026-12-12: PR #462 went DIRTY and failed every refresh for a day
    red = {"statusCheckRollup": [{"name": "test", "conclusion": "FAILURE"}]}
    for stuck in ({"mergeStateStatus": "DIRTY"}, {"mergeStateStatus": "BEHIND"}, red):
        assert _plan(_pr(**stuck))["action"] == "update", stuck
        assert _plan(_pr(**stuck), "same", "same")["action"] == "update", stuck


def test_a_pr_still_running_its_tests_is_left_to_finish():
    assert _plan(_pr(mergeStateStatus="BLOCKED"), "same", "same")["action"] == "wait"


def test_a_branch_whose_pr_was_never_opened_gets_one():
    plan = gdp.plan_update([], True, desired_sha="new", branch_sha="old",
                           automation_branch=AUTOMATION_BRANCH)
    assert plan["action"] == "recreate"


def test_unexpected_files_in_the_pr_still_stop_it():
    pr = _pr(files=[{"path": "tracking/performance-series.json"},
                    {"path": "scripts/execute_ticket.py"}])
    assert _plan(pr)["action"] == "blocked"


def test_plan_waits_for_identical_open_pr_and_updates_new_data():
    waiting = gdp.plan_update(
        [_pr()], True, desired_sha="same", branch_sha="same",
        automation_branch=AUTOMATION_BRANCH)
    update = gdp.plan_update(
        [_pr()], True, desired_sha="new", branch_sha="old",
        automation_branch=AUTOMATION_BRANCH)

    assert waiting["action"] == "wait"
    assert update == {"action": "update", "pr": 80,
                      "reason": "new generated data"}


def test_cli_fails_loudly_for_blocked_plan(tmp_path, capsys):
    input_path = tmp_path / "input.json"
    input_path.write_text(json.dumps({
        "prs": [_pr(), _pr(number=81)],
        "branch_exists": True,
        "desired_sha": "new",
        "branch_sha": "old",
    }))

    assert gdp.main([
        "--input", str(input_path),
        "--automation-branch", AUTOMATION_BRANCH,
    ]) == 2
    assert json.loads(capsys.readouterr().out)["action"] == "blocked"


def test_a_fork_pr_with_our_branch_name_is_ignored():
    fork = _pr(number=99, isCrossRepository=True)
    plan = gdp.plan_update([fork], False, desired_sha="new", branch_sha=None,
                           automation_branch=AUTOMATION_BRANCH)
    assert plan["action"] == "create"
    plan = gdp.plan_update([fork, _pr()], True, desired_sha="new", branch_sha="old",
                           automation_branch=AUTOMATION_BRANCH)
    assert plan["action"] == "update" and plan["pr"] != 99

import json
from pathlib import Path
import plistlib


ROOT = Path(__file__).resolve().parents[1]


def test_daily_refresh_validates_before_commit_and_push():
    workflow = (ROOT / ".github/workflows/daily-refresh.yml").read_text()

    test_step = "- name: Validate generated data"
    commit_step = "- name: Commit series if changed"

    assert test_step in workflow
    assert "python -m pytest tests -q" in workflow
    assert workflow.index(test_step) < workflow.index(commit_step)


def test_pull_request_ci_is_least_privilege_and_pr_associated():
    workflow_path = ROOT / ".github/workflows/ci.yml"

    assert workflow_path.exists()
    workflow = workflow_path.read_text()
    assert "pull_request:" in workflow
    assert "paths-ignore:" not in workflow
    assert "workflow_dispatch:" not in workflow
    assert "permissions:\n  contents: read" in workflow
    assert "concurrency:" in workflow
    assert "cancel-in-progress: true" in workflow
    assert "python -m pytest tests -q" in workflow


def test_launchd_executor_keeps_open_run_and_drops_close_writer():
    plist_path = ROOT / "launchd/com.dom.aistocks.executor.plist"
    with plist_path.open("rb") as handle:
        config = plistlib.load(handle)

    intervals = config["StartCalendarInterval"]
    assert intervals == [
        {"Weekday": weekday, "Hour": 6, "Minute": 35}
        for weekday in range(1, 6)
    ]


def test_hermes_context_is_bounded_and_carries_safety_rules():
    context_path = ROOT / ".hermes.md"

    assert context_path.exists()
    context = context_path.read_text()
    assert len(context) <= 20_000
    for required in (
        "origin/main",
        ".venv/bin/python -m pytest tests -q",
        "tracking/live/",
        "execute_ticket.py",
        "--confirm",
        "launchd",
        "scheduled",
        "CLAUDE.md",
    ):
        assert required in context


def test_daily_refresh_uses_repo_scoped_app_and_pr_associated_check():
    workflow = (ROOT / ".github/workflows/daily-refresh.yml").read_text()

    assert "actions/create-github-app-token@v2" in workflow
    assert "AI_STOCKS_AUTOMATION_APP_ID" in workflow
    assert "AI_STOCKS_AUTOMATION_PRIVATE_KEY" in workflow
    assert "automation/performance-series-v2" in workflow
    assert "scripts/generated_data_pr.py" in workflow
    assert '--automation-branch "$AUTOMATION_BRANCH"' in workflow
    assert "gh pr create" in workflow
    assert "gh pr checks \"$PR_NUMBER\" --required --watch --fail-fast" in workflow
    assert 'any(.check_runs[]; .name == "test" and .app.id == 15368' in workflow
    assert "gh pr merge --auto --squash" in workflow
    assert "--match-head-commit \"$PR_HEAD_SHA\"" in workflow
    assert "git push origin main" not in workflow
    assert "permissions:\n  contents: read" in workflow
    assert "/actions/workflows/ci.yml/dispatches" not in workflow
    assert "/actions/workflows/deploy-site.yml/dispatches" not in workflow
    assert "timeout-minutes: 30" in workflow


def test_hermes_cron_proposals_are_paused_script_only_and_order_safe():
    definition_path = ROOT / "automation/hermes/cron-definitions.json"
    definitions = json.loads(definition_path.read_text())

    assert {job["name"] for job in definitions["jobs"]} == {
        "ai-stocks-weekly-rating-report",
        "ai-stocks-earnings-sentinel-report",
        "ai-stocks-ops-health",
    }
    for job in definitions["jobs"]:
        assert job["paused"] is True
        assert job["no_agent"] is True
        assert job["deliver"] == "telegram"
        assert job["workdir"] == "/Users/dom/Hermes/projects/ai-stocks"
        wrapper = (ROOT / "automation/hermes" / job["source_script"]).read_text()
        for forbidden in ("execute_ticket", "--confirm", "git push", "gh pr"):
            assert forbidden not in wrapper


def test_daily_refresh_fails_closed_without_admin_read_permission():
    workflow = (ROOT / ".github/workflows/daily-refresh.yml").read_text()

    assert "AUTOMATION_CUTOVER_ENABLED: ${{ vars.AUTOMATION_CUTOVER_ENABLED }}" in workflow
    assert "AUTOMATION_CUTOVER_ENABLED is not true" in workflow
    # GITHUB_TOKEN cannot request Administration permission. Configuration is
    # verified at cutover; runtime operations and exact-SHA checks fail closed.
    assert "/branches/main/protection" not in workflow
    assert "/actions/permissions/workflow" not in workflow


def test_daily_refresh_waits_for_pr_api_to_report_pushed_head():
    """The PR API lags a just-pushed branch; comparing heads once failed three
    runs (2026-10-03, 2026-10-06 x2) and stranded the series PR."""
    workflow = (ROOT / ".github/workflows/daily-refresh.yml").read_text()
    step = workflow.split("- name: Create or locate generated-data PR")[1]
    step = step.split("- name: Require PR-associated test and auto-merge")[0]

    loop = step.index("for attempt in")
    lookup = step.index("headRefOid")
    verdict = step.index("does not match planned head")
    assert loop < lookup < verdict
    assert 'if [ "$head_sha" != "$expected_sha" ]; then' in step[lookup:verdict]


def test_docs_record_dispatch_failure_and_repo_scoped_app_recovery():
    design = (ROOT / "docs/ops/scheduled-automation-v1.md").read_text()

    assert "AI_STOCKS_AUTOMATION_TOKEN" not in design
    assert "fine-grained PAT" not in design
    assert "workflow_dispatch" in design
    assert "does not satisfy" in design
    assert "GitHub App" in design
    assert "Actions: read" in design
    assert "Checks: read" in design
    assert "Contents: read/write" in design
    assert "Pull requests: read/write" in design
    assert "PR 74" in design
    assert "automation/performance-series-v2" in design


def test_daily_refresh_runs_after_yahoo_publishes_and_checks_freshness():
    # 2026-10-13: slots before ~21:55 ET re-published the prior day and passed.
    import re
    workflow = (ROOT / ".github/workflows/daily-refresh.yml").read_text()
    crons = re.findall(r"cron: '(\d+) (\d+) \* \* ([\d-]+)'", workflow)
    assert crons, "daily-refresh must keep scheduled slots"
    for minute, hour, days in crons:
        # after the 16:00 ET close (20:00 UTC in EDT), same evening or overnight
        same_day = days == "1-5" and int(hour) >= 20
        overnight = days == "2-6" and int(hour) <= 12
        assert same_day or overnight, f"{hour}:{minute} UTC {days} precedes the close"
    last = max((c for c in crons if c[2] == "2-6"),
               key=lambda c: (int(c[1]), int(c[0])))
    assert f"github.event.schedule == '{last[0]} {last[1]} * * 2-6'" in workflow
    assert "python scripts/series_freshness.py $STRICT" in workflow


def test_site_refresh_launchd_dispatches_after_the_close_only():
    import plistlib
    with open(ROOT / "launchd/com.dom.aistocks.site-refresh.plist", "rb") as f:
        plist = plistlib.load(f)
    args = plist["ProgramArguments"]
    assert args[-5:] == ["workflow", "run", "daily-refresh.yml", "--ref", "main"]
    slots = plist["StartCalendarInterval"]
    assert {s["Weekday"] for s in slots} == {1, 2, 3, 4, 5}
    assert all((s["Hour"], s["Minute"]) >= (13, 0) for s in slots)   # PT, after 13:00 close


GATE_DESELECT = (
    "--deselect tests/test_targets_reweight_gate.py"
    "::test_targets_reflect_current_scores"
)


def test_rule25_gate_blocks_commits_not_publishing():
    refresh = (ROOT / ".github/workflows/daily-refresh.yml").read_text()
    deploy = (ROOT / ".github/workflows/deploy-site.yml").read_text()
    ci = (ROOT / ".github/workflows/ci.yml").read_text()
    assert f"python -m pytest tests -q {GATE_DESELECT}" in refresh
    assert f"python -m pytest tests -q {GATE_DESELECT}" in deploy
    # ci.yml keeps the gate for every PR but the automated series PR.
    assert ci.count(GATE_DESELECT) == 1
    assert '"$HEAD_REF" = "automation/performance-series-v2"' in ci
    assert '"$HEAD_REPO" = "$GITHUB_REPOSITORY"' in ci
    assert "          else\n            python -m pytest tests -q\n" in ci


def test_daily_refresh_skips_when_nothing_new_has_closed():
    workflow = (ROOT / ".github/workflows/daily-refresh.yml").read_text()
    due = workflow.index("series_freshness.py --due")
    assert due < workflow.index("- name: Rebuild performance series")
    rebuild = workflow.split("- name: Rebuild performance series")[1].split("- name:")[0]
    assert "steps.due.outputs.value == 'true'" in rebuild


def test_daily_refresh_only_alarms_when_the_night_is_lost():
    workflow = (ROOT / ".github/workflows/daily-refresh.yml").read_text()
    assert ("continue-on-error: ${{ github.event.schedule != '30 7 * * 2-6' }}"
            in workflow)
    assert "main moved after automation merge; refusing" not in workflow

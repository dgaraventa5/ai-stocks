"""Pure-decision tests for scripts/scheduled_run.py (rule 37). Offline."""
import datetime as dt
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import scheduled_run as sr  # noqa: E402
from run_home import RUN_FOLDER_REL, home_of  # noqa: E402

# Paths as imported, before any fixture redirects them. A scheduled run's
# pytest lives inside `.cache/run-checkout`, so these can be the live shadow
# checkout, lock, and dry-run/* branch.
_LIVE_ROOT = Path(sr.__file__).resolve().parent.parent
_LIVE_HOME = home_of(_LIVE_ROOT)
_LIVE_RUN_FOLDER = _LIVE_HOME / RUN_FOLDER_REL
_LIVE_LOCK = _LIVE_HOME / ".cache" / "scheduled-run.lock"


@pytest.fixture(autouse=True)
def _isolate_scheduled_run_paths(tmp_path, monkeypatch):
    """Keep every test off the live checkout, lock, and dry-run branches.

    `release --dry-run` retargets ROOT at RUN_FOLDER and deletes the current
    dry-run/* branch; `merge` does the same when pytest's cwd is the run
    folder. A 2026-12-24 shadow daily-watch lost its branch that way.
    """
    home = tmp_path / "scheduled-run-home"
    home.mkdir()
    run = home / ".cache" / "run-checkout"
    monkeypatch.setattr(sr, "HOME", home)
    monkeypatch.setattr(sr, "ROOT", home)
    monkeypatch.setattr(sr, "RUN_FOLDER", run)
    monkeypatch.setattr(sr, "LOCK_PATH", home / ".cache" / "scheduled-run.lock")
    monkeypatch.setattr(sr, "UNFINISHED", home / ".cache" / "unfinished-runs.json")
    monkeypatch.setattr(sr, "RUN_LOG", home / "tracking" / "scheduled-run-log.md")
    monkeypatch.setattr(sr, "DRY_RUN", False)
    monkeypatch.setattr(sr, "BASE_REF", "origin/main")
    monkeypatch.setattr(sr, "_WE_OWN_DRY_ENV", False)
    monkeypatch.delenv(sr.DRY_RUN_ENV, raising=False)


def _fake_sleep(monkeypatch, sleep):
    """Replace sleeping inside scheduled_run only. Patching the shared
    time.sleep also caught the standard library: subprocess.run(timeout=...)
    polls a child that has not exited yet with time.sleep(0.001), which added
    a stray sleep to the queueing test and nudged the fake clock
    (deploy-site run 50414670935, 2026-12-19)."""
    import time
    import types
    monkeypatch.setattr(sr, "time", types.SimpleNamespace(
        sleep=sleep, time=time.time))

NOW = dt.datetime(2026, 10, 12, 15, 45)


def test_fresh_lock_blocks_and_stale_lock_does_not():
    assert sr.lock_is_live({"started": "2026-10-12T15:00:00"}, NOW)
    assert not sr.lock_is_live({"started": "2026-10-12T09:00:00"}, NOW)
    assert not sr.lock_is_live(None, NOW)
    assert not sr.lock_is_live({"started": "garbage"}, NOW)


def test_clean_main_has_no_git_problems():
    assert sr.git_problems("main", [], 0) == []


def test_wrong_branch_dirty_tree_and_unpushed_main_are_each_reported():
    probs = sr.git_problems("feat/x", ["a.py", "b.py"], 2)
    assert len(probs) == 3
    assert "feat/x" in probs[0] and "2 tracked" in probs[1] and "ahead" in probs[2]


def test_only_scheduled_run_prs_count_as_stuck():
    prs = [{"number": 7, "headRefName": "auto/daily-watch-2026-10-09"},
           {"number": 8, "headRefName": "feat/something"}]
    assert sr.open_run_prs(prs) == ["#7 (auto/daily-watch-2026-10-09)"]


def test_filings_filtered_by_form_and_window_and_earnings_flagged():
    recent = {
        "form": ["8-K", "4", "8-K", "6-K", "8-K"],
        "accessionNumber": ["a-1", "a-2", "a-3", "a-4", "a-5"],
        "filingDate": ["2026-10-12", "2026-10-12", "2026-09-01", "2026-10-10", "bad"],
        "primaryDocument": ["x.htm"] * 5,
        "items": ["2.02,9.01", "", "5.02", "", "8.01"],
    }
    out = sr.filings_in_window(recent, dt.date(2026, 10, 9), dt.date(2026, 10, 12))
    assert [f["accession"] for f in out] == ["a-1", "a-4"]
    assert out[0]["earnings"] is True and out[1]["earnings"] is False
    assert out[0]["items"] == ["2.02", "9.01"]


def test_scan_is_blocked_when_lookups_mostly_fail_or_nothing_was_tried():
    assert sr.scan_blocked(0, 0)
    assert sr.scan_blocked(25, 25)
    assert sr.scan_blocked(25, 6)
    assert not sr.scan_blocked(25, 5)
    assert not sr.scan_blocked(200, 3)


def test_module_never_names_a_broker_write_tool():
    src = (Path(sr.__file__)).read_text()
    assert "place_" not in src and "_order(" not in src


def test_only_research_and_score_paths_may_be_staged():
    ok = ["per-stock/NVDA/news-log.md", "00-master/entry-holds.json",
          "tracking/score-history.csv"]
    assert sr.staged_violations(ok) == []
    bad = ["tracking/live/tickets/ticket-x.json", "scripts/evil.py",
           ".claude/settings.json", "CLAUDE.md", ".github/workflows/x.yml"]
    assert sr.staged_violations(ok + bad) == sorted(bad)


def test_run_branch_is_fixed_by_the_lock_and_sanitized():
    assert sr.run_branch({"job": "daily-watch", "started": "2026-10-12T15:51:00"}) \
        == "auto/daily-watch-2026-10-12"
    assert sr.run_branch({"job": "x:main --force", "started": "2026-10-12T15:51:00"}) \
        == "auto/xmain--force-2026-10-12"
    assert sr.run_branch(None) is None and sr.run_branch({"job": "a"}) is None
    assert sr.run_branch({"job": "daily-watch", "started": "2026-10-12T15:51:00",
                          "dry_run": True}) == "dry-run/daily-watch-2026-10-12"


def test_run_log_line_is_one_dated_line_per_run():
    lock = {"job": "daily-watch", "started": "2026-10-12T15:45:00"}
    assert (sr.run_log_line(lock, "quiet (scope 25,\n filings 1)")
            == "- **2026-10-12** (daily-watch) — quiet (scope 25, filings 1)")


def test_run_log_line_needs_a_lock_and_some_text():
    assert sr.run_log_line(None, "quiet") is None
    assert sr.run_log_line({"job": "daily-watch"}, "quiet") is None
    assert sr.run_log_line({"job": "x", "started": "2026-10-12T15:45:00"}, "  ") is None


def test_morning_reconciliation_status_files_do_not_block_a_run():
    assert sr.git_problems("main", ["tracking/live-status.json",
                                    "tracking/live-vs-model.json"], 0) == []
    probs = sr.git_problems("main", ["tracking/live-status.json",
                                     "00-master/portfolio.xlsx"], 0)
    assert len(probs) == 1 and "1 tracked" in probs[0] and "portfolio.xlsx" in probs[0]
    assert sr.staged_violations(sorted(sr.MACHINE_WRITTEN)) == []


def test_notification_text_is_an_argument_not_script():
    hostile = 'x" & (do shell script "rm -rf ~") & "\nline two'
    args = sr.notify_args(hostile)
    assert args[0] == "osascript" and args[-2] == "--"
    assert args[-1] == 'x" & (do shell script "rm -rf ~") & " line two'
    assert all("do shell script" not in a for a in args[:-1])
    assert sr.notify_args("   ") is None
    assert len(sr.notify_args("y" * 500)[-1]) == 230


# ── recovery from an interrupted land/merge (2026-11-06) ────────────────────
# The 2026-11-04 run's push was cut off by sleep. `land` could not be re-run
# (its commit already existed), the checkout stayed on the run branch, and the
# next two runs refused at preflight. These pin the fix.

def test_land_resumes_when_its_commit_exists_but_nothing_new_is_staged():
    assert sr.land_action(["per-stock/APP/news-log.md"], 0) == "commit"
    assert sr.land_action(["per-stock/APP/news-log.md"], 1) == "commit"
    assert sr.land_action([], 1) == "resume"
    assert sr.land_action([], 0) == "nothing"


def test_retry_stops_on_first_success_and_gives_up_after_the_delays():
    calls, slept = [], []
    results = iter([(1, "timed out"), (0, "ok"), (0, "never")])

    def attempt():
        calls.append(1)
        return next(results)

    assert sr.retry(attempt, (15, 60), sleep=slept.append) == (0, "ok")
    assert len(calls) == 2 and slept == [15]

    calls.clear(), slept.clear()
    assert sr.retry(lambda: (calls.append(1), (1, "down"))[1], (15, 60),
                    sleep=slept.append) == (1, "down")
    assert len(calls) == 3 and slept == [15, 60]


def test_ci_state_reads_gh_pr_checks_output():
    assert sr.ci_state("test\tpass\t1m2s\thttps://x") == "pass"
    assert sr.ci_state("test\tfail\t1m2s\thttps://x") == "fail"
    assert sr.ci_state("test\tpending\t0\thttps://x") == "pending"
    assert sr.ci_state("") == "pending"          # checks not registered yet


def test_hold_trailer_marks_a_run_that_chose_not_to_merge():
    assert sr.is_held(f"daily-watch: x\n\n{sr.HOLD_TRAILER}\n")
    assert not sr.is_held("daily-watch 2026-11-04: APP Q3 briefed")


BR = "auto/daily-watch-2026-11-04"
MACHINE = ["tracking/live-status.json", "tracking/live-vs-model.json"]


def test_not_on_a_run_branch_means_nothing_to_recover():
    assert sr.stranded_plan("main", [], 0, None, False)[0] == "none"
    assert sr.stranded_plan("feat/x", [], 3, None, False)[0] == "none"


def test_committed_but_unpushed_run_is_pushed_and_opened():
    # the 2026-11-04 case: one commit, no PR, morning recon files modified
    assert sr.stranded_plan(BR, MACHINE, 1, None, False)[0] == "open_pr"


def test_open_pr_from_a_stranded_run_is_merged_when_green():
    pr = {"number": 275, "state": "OPEN", "isDraft": False}
    assert sr.stranded_plan(BR, MACHINE, 1, pr, False)[0] == "merge"


def test_already_merged_or_empty_run_branch_just_returns_to_main():
    merged = {"number": 275, "state": "MERGED", "isDraft": False}
    assert sr.stranded_plan(BR, [], 1, merged, False)[0] == "return"
    assert sr.stranded_plan(BR, MACHINE, 0, None, False)[0] == "return"
    assert sr.stranded_plan("dry-run/daily-watch-2026-11-04", [], 1, None, False)[0] \
        == "none"


def test_unfinished_held_or_closed_runs_still_refuse():
    action, why = sr.stranded_plan(BR, ["tracking/scheduled-run-log.md"], 1,
                                   None, False)
    assert action == "refuse" and "uncommitted" in why
    assert sr.stranded_plan(BR, [], 1, None, True)[0] == "refuse"
    draft = {"number": 9, "state": "OPEN", "isDraft": True}
    assert sr.stranded_plan(BR, [], 1, draft, False)[0] == "refuse"
    closed = {"number": 9, "state": "CLOSED", "isDraft": False}
    assert sr.stranded_plan(BR, [], 1, closed, False)[0] == "refuse"


# ── end to end: replay the 2026-11-04 strand against a real git remote ──────

FAKE_GH = r'''#!{python}
import json, subprocess, sys
from pathlib import Path
state_path = Path({state!r})
st = json.loads(state_path.read_text())
a = sys.argv[1:]
def save(): state_path.write_text(json.dumps(st))
if a[:2] == ["pr", "list"] and "--head" not in a:
    print(json.dumps([{{"isCrossRepository": False, **p, "headRefName": p["head"]}}
                      for p in st["prs"] if p["state"] == "OPEN"]))
elif a[:2] == ["pr", "diff"]:
    pr = next(p for p in st["prs"] if p["number"] == int(a[2]))
    print("\n".join(pr.get("files", ["tracking/x.md"])))
elif a[:2] == ["pr", "close"]:
    next(p for p in st["prs"] if p["number"] == int(a[2]))["state"] = "CLOSED"
    save()
elif a[:2] == ["pr", "list"]:
    head = a[a.index("--head") + 1]
    print(json.dumps([{{"isCrossRepository": False, **p}} for p in st["prs"]
                      if p["head"] == head]))
elif a[:2] == ["pr", "create"]:
    head = a[a.index("--head") + 1]
    st["prs"].append({{"number": 100 + len(st["prs"]), "head": head,
                      "state": "OPEN", "isDraft": "--draft" in a}})
    save()
elif a[:2] == ["pr", "checks"]:
    print("test\t" + st["ci"] + "\t1m\thttps://ci")
elif a[:2] == ["pr", "view"]:
    pr = next(p for p in st["prs"] if p["number"] == int(a[2]))
    if "-q" in a:
        print(pr["head"])
    else: print(json.dumps({{"state": pr["state"], "mergeStateStatus":
                      "BEHIND" if st.get("behind") else "CLEAN"}}))
elif a[:2] == ["pr", "update-branch"]:
    if st.get("conflict"):
        sys.exit("Cannot update PR branch due to conflicts")
    st["behind"] = max(0, st["behind"] - 1)
    st["updates"] = st.get("updates", 0) + 1
    st["ci"] = st.get("ci_after_update", st["ci"])
    save()
elif a[:2] == ["pr", "merge"]:
    if st.get("behind"):
        sys.exit("X Pull request is not mergeable: the head branch is not "
                 "up to date with the base branch.")
    pr = next(p for p in st["prs"] if p["number"] == int(a[2]))
    subprocess.run(["git", "--git-dir", st["bare"], "update-ref",
                    "refs/heads/main", "refs/heads/" + pr["head"]], check=True)
    pr["state"] = "MERGED"
    save()
    if st.get("local_git_fails"):
        sys.exit("failed to run git: error: Your local changes to the following "
                 "files would be overwritten by checkout")
else:
    sys.exit("fake gh: unsupported " + " ".join(a))
'''


def _git(cwd, *args):
    import subprocess
    return subprocess.run(["git", *args], cwd=cwd, check=True,
                          capture_output=True, text=True).stdout.strip()


def _stranded_checkout(tmp_path, monkeypatch, ci="pass", prs=None, pushed=False):
    bare, work, bin_dir = tmp_path / "origin.git", tmp_path / "work", tmp_path / "bin"
    _git(tmp_path, "init", "-q", "--bare", "-b", "main", str(bare))
    _git(tmp_path, "clone", "-q", str(bare), str(work))
    for k, v in (("user.email", "t@example.com"), ("user.name", "t")):
        _git(work, "config", k, v)
    _git(work, "checkout", "-q", "-B", "main")   # whatever git's default is
    (work / "tracking").mkdir()
    (work / "tracking" / "live-status.json").write_text('{"as_of": "11-03"}\n')
    _git(work, "add", "-A"), _git(work, "commit", "-qm", "base")
    _git(work, "push", "-q", "origin", "main")
    # the 11-04 run: branch, research, commit — then the push never landed
    _git(work, "checkout", "-qb", BR)
    (work / "per-stock").mkdir()
    (work / "per-stock" / "news.md").write_text("APP Q3\n")
    _git(work, "add", "-A"), _git(work, "commit", "-qm", "daily-watch 2026-11-04: APP")
    if pushed:
        _git(work, "push", "-q", "origin", BR)
    # the next morning's reconciliation rewrites its status file
    (work / "tracking" / "live-status.json").write_text('{"as_of": "11-06"}\n')
    state = tmp_path / "gh.json"
    state.write_text(json.dumps({"prs": prs or [], "ci": ci, "bare": str(bare)}))
    bin_dir.mkdir()
    gh = bin_dir / "gh"
    gh.write_text(FAKE_GH.format(python=sys.executable, state=str(state)))
    gh.chmod(0o755)
    monkeypatch.setenv("PATH", f"{bin_dir}:{__import__('os').environ['PATH']}")
    monkeypatch.setattr(sr, "ROOT", work)
    _fake_sleep(monkeypatch, lambda s: None)
    return bare, work, state


def test_preflight_recovery_pushes_merges_and_returns_to_main(tmp_path, monkeypatch):
    bare, work, state = _stranded_checkout(tmp_path, monkeypatch)
    done, problems = sr.recover_stranded()
    assert problems == [], problems
    assert any("opened #100" in d for d in done) and "merged #100" in done
    assert _git(work, "rev-parse", "--abbrev-ref", "HEAD") == "main"
    assert (work / "per-stock" / "news.md").read_text() == "APP Q3\n"
    assert BR not in _git(work, "branch")
    # the reconciliation file the morning wrote survives for the new run to land
    assert "11-06" in (work / "tracking" / "live-status.json").read_text()


def test_preflight_recovery_leaves_a_red_ci_pr_open(tmp_path, monkeypatch):
    _, work, state = _stranded_checkout(tmp_path, monkeypatch, ci="fail")
    done, problems = sr.recover_stranded()
    assert len(problems) == 1 and "CI failed" in problems[0]
    assert _git(work, "rev-parse", "--abbrev-ref", "HEAD") == BR
    assert json.loads(state.read_text())["prs"][0]["state"] == "OPEN"


def test_preflight_recovery_merges_an_already_open_pr(tmp_path, monkeypatch):
    prs = [{"number": 275, "head": BR, "state": "OPEN", "isDraft": False}]
    _, work, state = _stranded_checkout(tmp_path, monkeypatch, prs=prs, pushed=True)
    done, problems = sr.recover_stranded()
    assert problems == [] and done[0] == "merged #275"
    assert _git(work, "rev-parse", "--abbrev-ref", "HEAD") == "main"


def test_preflight_recovery_never_lands_uncommitted_work(tmp_path, monkeypatch):
    _, work, state = _stranded_checkout(tmp_path, monkeypatch)
    (work / "per-stock" / "news.md").write_text("half-written\n")
    done, problems = sr.recover_stranded()
    assert done == [] and "uncommitted" in problems[0]
    assert json.loads(state.read_text())["prs"] == []


def test_rerunning_land_resumes_from_the_existing_commit(tmp_path, monkeypatch, capsys):
    bare, work, state = _stranded_checkout(tmp_path, monkeypatch)
    lock = work / ".cache" / "scheduled-run.lock"
    lock.parent.mkdir()
    lock.write_text(json.dumps({"job": "daily-watch",
                                "started": "2026-11-04T15:57:00"}))
    monkeypatch.setattr(sr, "LOCK_PATH", lock)
    _git(work, "checkout", "--", "tracking/live-status.json")  # nothing staged
    assert sr.land("daily-watch 2026-11-04: APP", None) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["resumed"] is True and out["pr"] == 100
    assert _git(bare, "rev-parse", BR) == _git(work, "rev-parse", "HEAD")
    assert sr.land("daily-watch 2026-11-04: APP", None) == 0   # idempotent
    assert len(json.loads(state.read_text())["prs"]) == 1


def test_held_land_opens_a_draft_that_recovery_refuses(tmp_path, monkeypatch, capsys):
    _, work, state = _stranded_checkout(tmp_path, monkeypatch)
    lock = work / ".cache" / "scheduled-run.lock"
    lock.parent.mkdir()
    lock.write_text(json.dumps({"job": "daily-watch",
                                "started": "2026-11-04T15:57:00"}))
    monkeypatch.setattr(sr, "LOCK_PATH", lock)
    (work / "per-stock" / "more.md").write_text("x\n")
    assert sr.land("daily-watch 2026-11-04: tests red", None, hold=True) == 0
    assert json.loads(state.read_text())["prs"][0]["isDraft"] is True
    _, problems = sr.recover_stranded()
    assert "held" in problems[0]


# --- main moved on while a run was stranded (2026-12-09 to 12-13, PR #456) ---

def _set(state, **kw):
    state.write_text(json.dumps({**json.loads(state.read_text()), **kw}))


def _open_run_pr():
    return [{"number": 456, "head": BR, "state": "OPEN", "isDraft": False}]


def test_recovery_updates_a_branch_that_is_behind_main(tmp_path, monkeypatch):
    _, work, state = _stranded_checkout(tmp_path, monkeypatch, prs=_open_run_pr(),
                                        pushed=True)
    _set(state, behind=2)                    # main moves again during the CI wait
    done, problems = sr.recover_stranded()
    assert problems == [], problems
    st = json.loads(state.read_text())
    assert st["updates"] == 2 and st["prs"][0]["state"] == "MERGED"
    assert _git(work, "rev-parse", "--abbrev-ref", "HEAD") == "main"
    assert "11-06" in (work / "tracking" / "live-status.json").read_text()


def test_an_updated_branch_must_pass_ci_again(tmp_path, monkeypatch):
    _, work, state = _stranded_checkout(tmp_path, monkeypatch, prs=_open_run_pr(),
                                        pushed=True)
    _set(state, behind=1, ci_after_update="fail")
    _, problems = sr.recover_stranded()
    assert "CI failed" in problems[0]
    assert json.loads(state.read_text())["prs"][0]["state"] == "OPEN"


def test_a_conflicting_branch_is_left_for_a_person(tmp_path, monkeypatch):
    _, work, state = _stranded_checkout(tmp_path, monkeypatch, prs=_open_run_pr(),
                                        pushed=True)
    _set(state, behind=1, conflict=True)
    _, problems = sr.recover_stranded()
    assert "could not update" in problems[0] and "conflicts" in problems[0]
    assert json.loads(state.read_text())["prs"][0]["state"] == "OPEN"


def test_updating_stops_when_main_never_holds_still(tmp_path, monkeypatch):
    _, work, state = _stranded_checkout(tmp_path, monkeypatch, prs=_open_run_pr(),
                                        pushed=True)
    _set(state, behind=99)
    _, problems = sr.recover_stranded()
    assert "still behind" in problems[0]
    assert json.loads(state.read_text())["updates"] == sr.MAX_BRANCH_UPDATES


def test_a_merge_that_landed_before_gh_failed_locally_counts(tmp_path, monkeypatch):
    # gh merges on GitHub, then switches branches locally, and that second
    # step trips over the reconciliation files. The PR is merged all the same.
    _, work, state = _stranded_checkout(tmp_path, monkeypatch, prs=_open_run_pr(),
                                        pushed=True)
    _set(state, local_git_fails=True)
    done, problems = sr.recover_stranded()
    assert problems == [] and done[0] == "merged #456"
    assert _git(work, "rev-parse", "--abbrev-ref", "HEAD") == "main"
    assert "11-06" in (work / "tracking" / "live-status.json").read_text()


# ── the runs' own folder (2026-12-14) ───────────────────────────────────────
# Runs used to share the main checkout. Another session's branch there refused
# eleven runs in a row, and one stranded run refused the ten after it.

import datetime as _dt
from zoneinfo import ZoneInfo as _Z


def _home(tmp_path, monkeypatch, **kw):
    """A main checkout with private state, wired to a fake GitHub, and every
    outside lookup healthy. Returns (bare, home, gh state)."""
    bare, home, state = _stranded_checkout(tmp_path, monkeypatch, **kw)
    _git(home, "checkout", "-qf", "main")
    (home / "tracking" / "live").mkdir()
    (home / "tracking" / "live" / "ticket.json").write_text("{}")
    (home / ".git" / "info" / "exclude").write_text(".cache/\ntracking/live\n")
    monkeypatch.setattr(sr, "HOME", home)
    monkeypatch.setattr(sr, "RUN_FOLDER", home / ".cache" / "run-checkout")
    monkeypatch.setattr(sr, "LOCK_PATH", home / ".cache" / "scheduled-run.lock")
    monkeypatch.setattr(sr, "UNFINISHED", home / ".cache" / "unfinished-runs.json")
    monkeypatch.setattr(sr, "_check_sec", lambda: None)
    monkeypatch.setattr(sr, "_check_yahoo", lambda: None)
    # sleeping moves a fake clock, so a wait ends without waiting
    clock = [_dt.datetime(2026, 12, 12, 8, 0, tzinfo=_dt.timezone.utc)]
    monkeypatch.setattr(sr, "_utcnow", lambda: clock[0])
    _fake_sleep(monkeypatch, lambda s: clock.__setitem__(
        0, clock[0] + _dt.timedelta(seconds=s)))
    return bare, home, state


def _preflight(capsys, job="weekly-scan", **kw):
    rc = sr.preflight(job, **kw)
    return rc, json.loads(capsys.readouterr().out)


def test_preflight_builds_a_folder_of_its_own(tmp_path, monkeypatch, capsys):
    _, home, _ = _home(tmp_path, monkeypatch)
    rc, out = _preflight(capsys)
    run = home / ".cache" / "run-checkout"
    assert rc == 0, out
    assert out["folder"] == str(run)
    assert _git(run, "rev-parse", "--abbrev-ref", "HEAD") == "main"
    assert not (run / "tracking" / "live").exists()   # private state stays home


def test_another_sessions_branch_in_the_main_checkout_does_not_block(
        tmp_path, monkeypatch, capsys):
    _, home, _ = _home(tmp_path, monkeypatch)
    _git(home, "checkout", "-qb", "site/alt-build-trackers")
    (home / "tracking" / "wip.md").write_text("someone's work\n")
    rc, out = _preflight(capsys)
    assert rc == 0
    assert _git(home, "rev-parse", "--abbrev-ref", "HEAD") == "site/alt-build-trackers"
    assert (home / "tracking" / "wip.md").read_text() == "someone's work\n"


def test_the_executors_status_files_reach_the_run_folder(tmp_path, monkeypatch, capsys):
    _, home, _ = _home(tmp_path, monkeypatch)
    (home / "tracking" / "live-status.json").write_text('{"as_of": "11-07"}\n')
    _preflight(capsys)
    run = home / ".cache" / "run-checkout"
    assert "11-07" in (run / "tracking" / "live-status.json").read_text()


def test_half_written_work_is_set_aside_and_the_next_run_starts_clean(
        tmp_path, monkeypatch, capsys):
    _, home, _ = _home(tmp_path, monkeypatch)
    _preflight(capsys, "rating-research")
    run = home / ".cache" / "run-checkout"
    monkeypatch.setattr(sr, "ROOT", run)
    assert sr.branch() == 0
    (run / "per-stock").mkdir(exist_ok=True)
    (run / "per-stock" / "half.md").write_text("half a briefing\n")
    sr.LOCK_PATH.unlink()                       # the session died
    capsys.readouterr()
    rc, out = _preflight(capsys)
    assert rc == 0, out
    assert not (run / "per-stock" / "half.md").exists()
    item = out["unfinished"][0]
    assert item["branch"].startswith("aside/")
    assert _git(run, "show", f"{item['branch']}:per-stock/half.md") == "half a briefing"


def test_a_red_pr_from_an_earlier_run_no_longer_blocks(tmp_path, monkeypatch, capsys):
    prs = [{"number": 456, "head": BR, "state": "OPEN", "isDraft": False}]
    _, home, state = _home(tmp_path, monkeypatch, ci="fail", prs=prs, pushed=True)
    rc, out = _preflight(capsys)
    assert rc == 0
    assert out["unfinished"][0]["pr"] == 456
    assert json.loads(state.read_text())["prs"][0]["state"] == "OPEN"


def test_a_green_pr_left_by_an_earlier_run_is_merged(tmp_path, monkeypatch, capsys):
    prs = [{"number": 456, "head": BR, "state": "OPEN", "isDraft": False}]
    _, home, state = _home(tmp_path, monkeypatch, prs=prs, pushed=True)
    rc, out = _preflight(capsys)
    assert rc == 0 and out["unfinished"] == []
    assert json.loads(state.read_text())["prs"][0]["state"] == "MERGED"
    assert (home / ".cache" / "run-checkout" / "per-stock" / "news.md").exists()


def test_resolving_an_unfinished_run_closes_its_pr_and_clears_it(
        tmp_path, monkeypatch, capsys):
    prs = [{"number": 456, "head": BR, "state": "OPEN", "isDraft": False}]
    _, home, state = _home(tmp_path, monkeypatch, ci="fail", prs=prs, pushed=True)
    _preflight(capsys)
    assert sr.resolved(BR) == 0
    assert json.loads(state.read_text())["prs"][0]["state"] == "CLOSED"
    assert json.loads(sr.UNFINISHED.read_text()) == []
    assert sr.resolved("main") == 1             # only ever a run's own branch


def test_a_passing_lookup_failure_is_retried(tmp_path, monkeypatch, capsys):
    _home(tmp_path, monkeypatch)
    answers = iter(["Yahoo Finance returned no price rows", None])
    monkeypatch.setattr(sr, "_check_yahoo", lambda: next(answers))
    rc, out = _preflight(capsys)
    assert rc == 0


def test_a_long_outage_asks_to_be_called_again_then_gives_up(
        tmp_path, monkeypatch, capsys):
    _home(tmp_path, monkeypatch)
    monkeypatch.setattr(sr, "_check_sec", lambda: "SEC EDGAR unreachable")
    began = sr._utcnow()
    rc, out = _preflight(capsys)
    assert rc == sr.EXIT_AGAIN and "SEC" in out["waiting_for"][0]
    assert sr._read_lock() is None              # waiting never blocks other jobs
    rcs = []
    while rc == sr.EXIT_AGAIN:
        rc, out = _preflight(capsys)
        rcs.append(rc)
    assert rc == 1 and "SEC" in out["problems"][0]
    assert sr._utcnow() - began >= _dt.timedelta(hours=sr.MAX_WAIT_HOURS)


def test_a_second_job_queues_behind_a_live_one(tmp_path, monkeypatch, capsys):
    _home(tmp_path, monkeypatch)
    sr.LOCK_PATH.parent.mkdir()
    sr.LOCK_PATH.write_text(json.dumps({"job": "daily-watch",
                                        "started": _dt.datetime.now().isoformat()}))
    ticks = []
    def sleep(s):
        ticks.append(s)
        if len(ticks) == 2:
            sr.LOCK_PATH.unlink()
    _fake_sleep(monkeypatch, sleep)
    rc, out = _preflight(capsys, "weekly-scan")
    assert rc == 0 and ticks == [sr.RETRY_SECONDS] * 2
    assert sr._read_lock()["job"] == "weekly-scan"


def test_the_lock_can_only_be_taken_once(tmp_path, monkeypatch):
    monkeypatch.setattr(sr, "LOCK_PATH", tmp_path / "c" / "l.lock")
    assert sr.take_lock("daily-watch", _dt.datetime.now()) is True
    assert sr.take_lock("tsla-brief", _dt.datetime.now()) is False
    assert sr._read_lock()["job"] == "daily-watch"


def test_release_leaves_another_jobs_lock_alone(tmp_path, monkeypatch):
    monkeypatch.setattr(sr, "LOCK_PATH", tmp_path / "l.lock")
    sr.take_lock("daily-watch", _dt.datetime.now())
    assert sr.release("weekly-scan") == 1 and sr.LOCK_PATH.exists()
    assert sr.release("daily-watch") == 0 and not sr.LOCK_PATH.exists()
    assert sr.release("daily-watch") == 0       # already gone is fine


def test_the_daily_watch_waits_for_the_new_york_close():
    et = _Z("America/New_York")
    def wait(*a):
        return sr.seconds_until_close("daily-watch", _dt.datetime(*a, tzinfo=et))
    assert wait(2026, 12, 3, 15, 51) == 19 * 60      # the 12-03 laptop-on-ET case
    assert wait(2026, 12, 3, 18, 45) == 0
    assert wait(2026, 12, 3, 7, 0) == 0              # catching up on yesterday
    assert wait(2026, 12, 5, 12, 0) == 0             # Saturday
    assert sr.seconds_until_close(
        "weekly-scan", _dt.datetime(2026, 12, 3, 12, 0, tzinfo=et)) == 0


def test_branch_refuses_outside_the_runs_own_folder(tmp_path, monkeypatch, capsys):
    _, home, _ = _home(tmp_path, monkeypatch)
    _preflight(capsys)
    assert sr.branch() == 1                          # ROOT is still the main checkout
    assert _git(home, "rev-parse", "--abbrev-ref", "HEAD") == "main"


def test_a_taken_branch_name_gets_a_suffix(tmp_path, monkeypatch, capsys):
    _, home, _ = _home(tmp_path, monkeypatch)
    _preflight(capsys)
    today = f"{_dt.datetime.now():%Y-%m-%d}"
    run = home / ".cache" / "run-checkout"
    _git(home, "push", "-q", "origin", f"main:refs/heads/auto/weekly-scan-{today}")
    monkeypatch.setattr(sr, "ROOT", run)
    assert sr.branch() == 0
    assert _git(run, "rev-parse", "--abbrev-ref", "HEAD") == f"auto/weekly-scan-{today}-2"
    assert sr.run_branch(sr._read_lock()) == f"auto/weekly-scan-{today}-2"


def test_the_linked_private_folder_can_never_be_staged():
    assert sr.staged_violations(["tracking/live"]) == ["tracking/live"]


def test_a_landed_run_brings_the_main_checkout_up_to_date(tmp_path, monkeypatch, capsys):
    bare, home, _ = _home(tmp_path, monkeypatch)
    _preflight(capsys)
    run = home / ".cache" / "run-checkout"
    monkeypatch.setattr(sr, "ROOT", run)
    sr.branch()
    (run / "tracking" / "new.md").write_text("landed\n")
    assert sr.land("weekly-scan: x", None) == 0 and sr.merge() == 0
    assert (home / "tracking" / "new.md").read_text() == "landed\n"
    assert _git(home, "rev-parse", "HEAD") == _git(bare, "rev-parse", "main")


def test_a_busy_main_checkout_is_left_alone_after_landing(tmp_path, monkeypatch, capsys):
    _, home, _ = _home(tmp_path, monkeypatch)
    _git(home, "checkout", "-qb", "feature")
    before = _git(home, "rev-parse", "HEAD")
    monkeypatch.setattr(sr, "ROOT", sr.RUN_FOLDER)
    note = sr.sync_home()
    assert "feature" in note and _git(home, "rev-parse", "HEAD") == before


def test_a_strangers_pr_is_never_merged_or_mentioned(tmp_path, monkeypatch, capsys):
    # the repo is public: anyone can open a PR from a fork branch named auto/x
    prs = [{"number": 900, "head": BR, "state": "OPEN", "isDraft": False,
            "isCrossRepository": True}]
    _, _, state = _home(tmp_path, monkeypatch, prs=prs, pushed=True)
    rc, out = _preflight(capsys)
    assert rc == 0 and out["unfinished"] == [] and out["recovered"] == []
    assert json.loads(state.read_text())["prs"][0]["state"] == "OPEN"
    assert sr._find_pr(BR) is None


def test_a_run_pr_holding_anything_but_research_is_not_merged(
        tmp_path, monkeypatch, capsys):
    prs = [{"number": 456, "head": BR, "state": "OPEN", "isDraft": False,
            "files": ["tracking/x.md", "scripts/execute_ticket.py"]}]
    _, _, state = _home(tmp_path, monkeypatch, prs=prs, pushed=True)
    rc, out = _preflight(capsys)
    assert "scripts/execute_ticket.py" in out["unfinished"][0]["why"]
    assert json.loads(state.read_text())["prs"][0]["state"] == "OPEN"


def test_a_killed_preflight_does_not_hold_the_lock(tmp_path, monkeypatch, capsys):
    _home(tmp_path, monkeypatch)
    import subprocess
    dead = subprocess.Popen(["true"])
    dead.wait()
    sr.LOCK_PATH.parent.mkdir()
    sr.LOCK_PATH.write_text(json.dumps({
        "job": "weekly-scan", "pid": dead.pid,
        "started": _dt.datetime.now().isoformat()}))
    rc, out = _preflight(capsys)
    assert rc == 0, out
    assert sr._read_lock()["pid"] is None       # the session owns it from here


def test_a_lock_is_never_visible_before_it_says_who_holds_it(tmp_path, monkeypatch):
    # a second run that read the file before its text arrived deleted it
    _home(tmp_path, monkeypatch)
    sr.LOCK_PATH.parent.mkdir(exist_ok=True)
    seen = []
    real = sr.json.dump

    def spy(*a, **k):
        seen.append(sr.LOCK_PATH.exists())
        return real(*a, **k)

    monkeypatch.setattr(sr.json, "dump", spy)
    assert sr.take_lock("daily-watch", _dt.datetime.now())
    assert seen == [False] and sr._read_lock()["job"] == "daily-watch"
    assert not sr.take_lock("weekly-scan", _dt.datetime.now())
    assert [p.name for p in sr.LOCK_PATH.parent.iterdir()
            if "lock" in p.name] == [sr.LOCK_PATH.name]


def test_annual_and_quarterly_reports_are_listed_and_marked():
    # 2026-12-16: AVGO's 10-K (new $15.7B customer loan, one distributor 49% of
    # revenue) was not in the scan; only a news headline caught it.
    forms = ["10-K", "10-Q", "20-F", "40-F", "10-K/A", "10-Q/A", "8-K", "4", "S-8"]
    recent = {
        "form": forms,
        "accessionNumber": [f"a-{i}" for i in range(len(forms))],
        "filingDate": ["2026-12-16"] * len(forms),
        "primaryDocument": ["x.htm"] * len(forms),
        "items": [""] * 6 + ["8.01", "", ""],
    }
    out = sr.filings_in_window(recent, dt.date(2026, 12, 14), dt.date(2026, 12, 17))
    assert [f["form"] for f in out] == forms[:7]
    assert [f["report"] for f in out] == [True] * 6 + [False]
    assert not any(f["earnings"] for f in out)


def test_callers_that_name_their_forms_still_get_only_those():
    recent = {"form": ["10-K", "8-K"], "accessionNumber": ["a", "b"],
              "filingDate": ["2026-12-16"] * 2, "primaryDocument": ["x.htm"] * 2,
              "items": ["", "2.02"]}
    out = sr.filings_in_window(recent, dt.date(2026, 12, 14),
                               dt.date(2026, 12, 17), {"8-K"})
    assert [f["form"] for f in out] == ["8-K"]


def test_scan_report_lists_names_with_a_new_annual_or_quarterly_report():
    filings = [{"ticker": "AVGO", "report": True, "earnings": False},
               {"ticker": "MU", "report": False, "earnings": True},
               {"ticker": "AVGO", "report": True, "earnings": False}]
    assert sr.names_with_reports(filings) == ["AVGO"]


# ── dry-run / shadow host (Phase 1 migration) ───────────────────────────────

def test_base_ref_without_dry_run_is_refused(capsys):
    assert sr.main(["--base-ref", "abc123", "release", "--job", "daily-watch"]) == 1
    assert "--base-ref requires --dry-run" in capsys.readouterr().out
    sr.configure_run(dry_run=False)


def test_dry_run_flag_is_accepted_after_the_subcommand(monkeypatch, capsys):
    monkeypatch.setattr(sr, "release", lambda job: 0)
    assert sr.main(["release", "--job", "daily-watch", "--dry-run"]) == 0
    assert sr.DRY_RUN is True
    sr.configure_run(dry_run=False)


def test_scheduled_run_tests_do_not_use_the_live_home_paths():
    assert sr.HOME.resolve() != _LIVE_HOME.resolve()
    assert sr.ROOT.resolve() != _LIVE_ROOT.resolve()
    assert sr.RUN_FOLDER.resolve() != _LIVE_RUN_FOLDER.resolve()
    assert sr.LOCK_PATH.resolve() != _LIVE_LOCK.resolve()


def _live_shadow_snapshot():
    branch = head = None
    if (_LIVE_RUN_FOLDER / ".git").exists():
        branch = _git(_LIVE_RUN_FOLDER, "rev-parse", "--abbrev-ref", "HEAD")
        head = _git(_LIVE_RUN_FOLDER, "rev-parse", "HEAD")
    lock = _LIVE_LOCK.read_text() if _LIVE_LOCK.exists() else None
    return branch, head, lock


def test_dry_run_release_and_merge_leave_a_live_shadow_checkout_alone(capsys):
    before = _live_shadow_snapshot()
    assert sr.main(["release", "--job", "daily-watch", "--dry-run"]) == 0
    sr.configure_run(dry_run=False)
    monkeypatch_dry = sr.DRY_RUN
    sr.DRY_RUN = True
    try:
        assert sr.merge() == 0
    finally:
        sr.DRY_RUN = monkeypatch_dry
        sr.configure_run(dry_run=False)
    assert _live_shadow_snapshot() == before


def test_dry_run_preflight_does_not_merge_a_live_green_pr(
        tmp_path, monkeypatch, capsys):
    prs = [{"number": 456, "head": BR, "state": "OPEN", "isDraft": False}]
    _, home, state = _home(tmp_path, monkeypatch, prs=prs, pushed=True)
    monkeypatch.setattr(sr, "DRY_RUN", True)
    rc, out = _preflight(capsys)
    assert rc == 0, out
    assert out.get("dry_run") is True
    assert json.loads(state.read_text())["prs"][0]["state"] == "OPEN"
    assert out["unfinished"] == [] or all(
        i.get("pr") != 456 or "merged" not in str(i) for i in out["unfinished"])


def test_live_preflight_still_merges_a_green_pr(tmp_path, monkeypatch, capsys):
    prs = [{"number": 456, "head": BR, "state": "OPEN", "isDraft": False}]
    _, home, state = _home(tmp_path, monkeypatch, prs=prs, pushed=True)
    monkeypatch.setattr(sr, "DRY_RUN", False)
    rc, out = _preflight(capsys)
    assert rc == 0 and out["unfinished"] == []
    assert json.loads(state.read_text())["prs"][0]["state"] == "MERGED"


def test_dry_run_land_commits_locally_and_does_not_push_or_open_a_pr(
        tmp_path, monkeypatch, capsys):
    bare, home, state = _home(tmp_path, monkeypatch)
    monkeypatch.setattr(sr, "DRY_RUN", True)
    rc, ready = _preflight(capsys)
    assert rc == 0, ready
    run = home / ".cache" / "run-checkout"
    monkeypatch.setattr(sr, "ROOT", run)
    assert sr.branch() == 0
    capsys.readouterr()
    branch = _git(run, "rev-parse", "--abbrev-ref", "HEAD")
    assert branch.startswith("dry-run/")
    (run / "per-stock").mkdir(exist_ok=True)
    (run / "per-stock" / "more.md").write_text("shadow\n")
    assert sr.land("daily-watch shadow", None) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["dry_run"] is True and out["pushed"] is False and out["pr"] is None
    assert json.loads(state.read_text())["prs"] == []
    assert "dry-run/" not in _git(bare, "branch")
    assert "shadow" in (run / "per-stock" / "more.md").read_text()


def test_dry_run_merge_and_notify_are_no_ops(tmp_path, monkeypatch, capsys):
    _, home, _ = _home(tmp_path, monkeypatch)
    monkeypatch.setattr(sr, "DRY_RUN", True)
    assert _preflight(capsys)[0] == 0
    run = home / ".cache" / "run-checkout"
    monkeypatch.setattr(sr, "ROOT", run)
    assert sr.branch() == 0
    capsys.readouterr()
    branch = _git(run, "rev-parse", "--abbrev-ref", "HEAD")
    assert branch.startswith("dry-run/")
    assert sr.merge() == 0
    assert json.loads(capsys.readouterr().out)["skipped"]
    assert sr.notify("anything") == 0
    assert json.loads(capsys.readouterr().out)["dry_run"] is True
    # Isolated folder is reset; the live run-checkout is untouched by autouse.
    assert _git(run, "rev-parse", "--abbrev-ref", "HEAD") == "main"


def test_dry_run_resolved_does_not_close_the_live_pr(
        tmp_path, monkeypatch, capsys):
    prs = [{"number": 456, "head": BR, "state": "OPEN", "isDraft": False}]
    _, home, state = _home(tmp_path, monkeypatch, ci="fail", prs=prs, pushed=True)
    _preflight(capsys)                       # live: lists the red PR as unfinished
    monkeypatch.setattr(sr, "DRY_RUN", True)
    assert sr.resolved(BR) == 0
    assert json.loads(state.read_text())["prs"][0]["state"] == "OPEN"


def test_dry_run_can_pin_the_run_folder_to_a_prior_sha(
        tmp_path, monkeypatch, capsys):
    bare, home, _ = _home(tmp_path, monkeypatch)
    first = _git(home, "rev-parse", "HEAD")
    (home / "tracking" / "later.md").write_text("later\n")
    _git(home, "add", "tracking/later.md")
    _git(home, "commit", "-qm", "later")
    _git(home, "push", "-q", "origin", "main")
    monkeypatch.setattr(sr, "DRY_RUN", True)
    monkeypatch.setattr(sr, "BASE_REF", first)
    rc, out = _preflight(capsys)
    assert rc == 0, out
    run = home / ".cache" / "run-checkout"
    assert _git(run, "rev-parse", "HEAD") == first
    assert not (run / "tracking" / "later.md").exists()
    assert sr._read_lock()["base_ref"] == first


def test_branch_reads_the_pinned_base_ref_back_from_the_lock(
        tmp_path, monkeypatch, capsys):
    _, home, _ = _home(tmp_path, monkeypatch)
    first = _git(home, "rev-parse", "HEAD")
    (home / "tracking" / "later.md").write_text("later\n")
    _git(home, "add", "tracking/later.md")
    _git(home, "commit", "-qm", "later")
    _git(home, "push", "-q", "origin", "main")
    monkeypatch.setattr(sr, "DRY_RUN", True)
    monkeypatch.setattr(sr, "BASE_REF", first)
    rc, out = _preflight(capsys)
    assert rc == 0, out
    run = home / ".cache" / "run-checkout"
    monkeypatch.setattr(sr, "ROOT", run)
    monkeypatch.setattr(sr, "DRY_RUN", False)
    monkeypatch.setattr(sr, "BASE_REF", "origin/main")
    assert sr.main(["branch"]) == 0
    assert _git(run, "rev-parse", "HEAD") == first
    assert _git(run, "rev-parse", "--abbrev-ref", "HEAD").startswith("dry-run/")


def test_dry_run_merge_returns_the_folder_to_main_and_drops_the_branch(
        tmp_path, monkeypatch, capsys):
    _, home, _ = _home(tmp_path, monkeypatch)
    monkeypatch.setattr(sr, "DRY_RUN", True)
    assert _preflight(capsys)[0] == 0
    run = home / ".cache" / "run-checkout"
    monkeypatch.setattr(sr, "ROOT", run)
    assert sr.branch() == 0
    capsys.readouterr()
    branch = _git(run, "rev-parse", "--abbrev-ref", "HEAD")
    (run / "tracking" / "shadow.md").write_text("shadow\n")
    _git(run, "add", "tracking/shadow.md")
    _git(run, "commit", "-qm", "shadow")
    sha = _git(run, "rev-parse", "HEAD")
    assert sr.merge() == 0
    out = json.loads(capsys.readouterr().out)
    assert out["sha"] == sha
    assert _git(run, "rev-parse", "--abbrev-ref", "HEAD") == "main"
    assert branch not in _git(run, "branch")


def test_dry_run_release_prints_the_shadow_commit_sha(
        tmp_path, monkeypatch, capsys):
    _, home, _ = _home(tmp_path, monkeypatch)
    monkeypatch.setattr(sr, "DRY_RUN", True)
    assert _preflight(capsys)[0] == 0
    run = home / ".cache" / "run-checkout"
    monkeypatch.setattr(sr, "ROOT", run)
    assert sr.branch() == 0
    capsys.readouterr()
    (run / "tracking" / "shadow.md").write_text("shadow\n")
    _git(run, "add", "tracking/shadow.md")
    _git(run, "commit", "-qm", "shadow")
    sha = _git(run, "rev-parse", "HEAD")
    monkeypatch.setattr(sr, "ROOT", home)
    assert sr.release("weekly-scan") == 0
    printed = capsys.readouterr().out
    assert f"dry-run commit {sha}" in printed
    assert _git(run, "rev-parse", "--abbrev-ref", "HEAD") == "main"


def test_live_preflight_discards_a_dry_run_branch_without_pushing_it(
        tmp_path, monkeypatch, capsys):
    bare, home, state = _home(tmp_path, monkeypatch)
    monkeypatch.setattr(sr, "DRY_RUN", True)
    assert _preflight(capsys)[0] == 0
    run = home / ".cache" / "run-checkout"
    monkeypatch.setattr(sr, "ROOT", run)
    assert sr.branch() == 0
    (run / "tracking" / "shadow.md").write_text("shadow\n")
    _git(run, "add", "tracking/shadow.md")
    _git(run, "commit", "-qm", "shadow land")
    sr.LOCK_PATH.unlink()          # leave the dry-run branch in place
    capsys.readouterr()
    monkeypatch.setattr(sr, "ROOT", home)
    monkeypatch.setattr(sr, "DRY_RUN", False)
    rc, out = _preflight(capsys)
    assert rc == 0, out
    assert _git(run, "rev-parse", "--abbrev-ref", "HEAD") == "main"
    assert "dry-run/" not in _git(bare, "branch")
    assert json.loads(state.read_text())["prs"] == []
    assert not (run / "tracking" / "shadow.md").exists()


def test_dry_run_preflight_does_not_reset_a_stranded_live_run(
        tmp_path, monkeypatch, capsys):
    _, home, _ = _home(tmp_path, monkeypatch)
    assert _preflight(capsys)[0] == 0
    run = home / ".cache" / "run-checkout"
    today = f"{_dt.datetime.now():%Y-%m-%d}"
    live = f"auto/weekly-scan-{today}"
    _git(run, "checkout", "-qb", live)
    (run / "tracking" / "live-cut-off.md").write_text("keep\n")
    _git(run, "add", "tracking/live-cut-off.md")
    _git(run, "commit", "-qm", "cut off")
    sr.release("weekly-scan")
    capsys.readouterr()
    monkeypatch.setattr(sr, "DRY_RUN", True)
    rc, out = _preflight(capsys)
    assert rc == 1
    assert "dry-run will not reset" in json.dumps(out)
    assert _git(run, "rev-parse", "--abbrev-ref", "HEAD") == live
    assert (run / "tracking" / "live-cut-off.md").read_text() == "keep\n"


def test_unresolvable_base_ref_exits_1_without_waiting(
        tmp_path, monkeypatch, capsys):
    _home(tmp_path, monkeypatch)
    monkeypatch.setattr(sr, "DRY_RUN", True)
    monkeypatch.setattr(sr, "BASE_REF", "no-such-ref-xyz")
    rc, out = _preflight(capsys)
    assert rc == 1
    assert "could not resolve base ref" in json.dumps(out)


@pytest.mark.parametrize("ref", ["deadbeefdeadbeef", "origin/no-such-branch"])
def test_unknown_hex_or_origin_ref_does_not_fall_back_to_fetch_head(
        tmp_path, monkeypatch, capsys, ref):
    _home(tmp_path, monkeypatch)
    sha, problem = sr.resolve_base_ref(ref)
    assert sha == "" and "could not resolve base ref" in problem
    monkeypatch.setattr(sr, "DRY_RUN", True)
    monkeypatch.setattr(sr, "BASE_REF", ref)
    rc, out = _preflight(capsys)
    assert rc == 1
    assert "could not resolve base ref" in json.dumps(out)


def test_base_ref_main_pins_origin_main_not_a_stale_local_main(
        tmp_path, monkeypatch, capsys):
    _, home, _ = _home(tmp_path, monkeypatch)
    monkeypatch.setattr(sr, "DRY_RUN", True)
    assert _preflight(capsys)[0] == 0
    run = home / ".cache" / "run-checkout"
    stale = _git(run, "rev-parse", "HEAD")
    (home / "tracking" / "fresh.md").write_text("fresh\n")
    _git(home, "add", "tracking/fresh.md")
    _git(home, "commit", "-qm", "fresh")
    _git(home, "push", "-q", "origin", "main")
    fresh = _git(home, "rev-parse", "HEAD")
    _git(run, "reset", "-q", "--hard", stale)
    sr.release("weekly-scan")
    capsys.readouterr()
    monkeypatch.setattr(sr, "BASE_REF", "main")
    rc, out = _preflight(capsys)
    assert rc == 0, out
    assert _git(run, "rev-parse", "HEAD") == fresh
    assert _git(run, "rev-parse", "HEAD") != stale


def test_stale_dry_run_lock_is_not_inherited(tmp_path, monkeypatch):
    monkeypatch.setattr(sr, "LOCK_PATH", tmp_path / "scheduled-run.lock")
    monkeypatch.setattr(sr, "DRY_RUN", False)
    monkeypatch.delenv("SCHEDULED_RUN_DRY_RUN", raising=False)
    old = (_dt.datetime.now() - _dt.timedelta(hours=5)).isoformat(timespec="seconds")
    sr.LOCK_PATH.write_text(json.dumps({
        "job": "daily-watch", "started": old, "dry_run": True,
        "base_ref": "deadbeef"}))
    assert sr.dry_run_active() is False
    assert sr.active_base_ref() == "origin/main"
    sr.LOCK_PATH.write_text(json.dumps({
        "job": "daily-watch",
        "started": _dt.datetime.now().isoformat(timespec="seconds"),
        "pid": 999999, "dry_run": True, "base_ref": "deadbeef"}))
    assert sr.dry_run_active() is False


def test_exported_dry_run_env_is_not_cleared(monkeypatch):
    monkeypatch.setenv("SCHEDULED_RUN_DRY_RUN", "1")
    monkeypatch.setattr(sr, "_WE_OWN_DRY_ENV", False)
    assert sr.configure_run(dry_run=False) is None
    assert sr.DRY_RUN is True
    assert __import__("os").environ.get("SCHEDULED_RUN_DRY_RUN") == "1"
    monkeypatch.delenv("SCHEDULED_RUN_DRY_RUN", raising=False)
    monkeypatch.setattr(sr, "_WE_OWN_DRY_ENV", False)
    sr.configure_run(dry_run=False)


def test_expired_lock_still_does_not_push_a_dry_run_branch(
        tmp_path, monkeypatch, capsys):
    bare, home, state = _home(tmp_path, monkeypatch)
    monkeypatch.setattr(sr, "DRY_RUN", True)
    assert _preflight(capsys)[0] == 0
    run = home / ".cache" / "run-checkout"
    monkeypatch.setattr(sr, "ROOT", run)
    assert sr.branch() == 0
    capsys.readouterr()
    branch = _git(run, "rev-parse", "--abbrev-ref", "HEAD")
    (run / "tracking" / "shadow.md").write_text("shadow\n")
    lock = json.loads(sr.LOCK_PATH.read_text())
    lock["started"] = (_dt.datetime.now() - _dt.timedelta(hours=5)).isoformat(
        timespec="seconds")
    lock.pop("seen", None)
    sr.LOCK_PATH.write_text(json.dumps(lock))
    monkeypatch.setattr(sr, "DRY_RUN", False)
    monkeypatch.delenv("SCHEDULED_RUN_DRY_RUN", raising=False)
    sr.configure_run(dry_run=False)
    assert sr.dry_run_active() is False
    assert sr.land("shadow after expiry", None) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["pushed"] is False and out["pr"] is None
    assert branch not in _git(bare, "branch")
    assert json.loads(state.read_text())["prs"] == []


def test_live_recovery_refuses_a_dry_run_trailer_on_an_auto_branch(
        tmp_path, monkeypatch):
    _, work, state = _stranded_checkout(tmp_path, monkeypatch)
    _git(work, "commit", "--amend", "-qm",
         "shadow leftover\n\nDry-run: true")
    done, problems = sr.recover_stranded()
    assert done == [] and "dry-run" in problems[0]
    assert json.loads(state.read_text())["prs"] == []
    assert _git(work, "rev-parse", "--abbrev-ref", "HEAD") == BR

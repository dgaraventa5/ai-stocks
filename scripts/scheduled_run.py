"""Deterministic helpers for the unattended scheduled reports (CLAUDE.md rule 37).

The scheduled skills (/daily-watch, /weekly-scan, /rating-research) are run by
an LLM session with nobody at the keyboard. Everything that must not be left
to judgment lives here instead:

  preflight      get the run ready, or say it has to wait. It builds or resets
                 the runs' OWN project folder (`.cache/run-checkout`, a
                 separate clone), so whatever another session is doing in the
                 main checkout cannot block a run. Work an earlier run left
                 behind is landed if it is good and set aside if it is not:
                 it is listed under `unfinished`, never in the way. Then it
                 checks SEC, Yahoo and GitHub and takes a lock.
                 Exit 0: ready, `cd` to the printed folder. Exit 75: something
                 is busy, down or (daily watch) New York has not closed yet;
                 run the same command again. Exit 1: gave up after
                 MAX_WAIT_HOURS; the day is lost and Dom should hear about it.
                 It never degrades to a partial report (the 2026-06..09 cloud
                 scans did, for months).
  resolved       an unfinished run's work was redone or is not needed: close
                 its PR and stop listing it.
  scan-filings   list recent 8-K / 6-K filings and annual and quarterly
                 reports (10-K, 10-Q, 20-F, 40-F) from SEC EDGAR for the watch
                 scope or the whole watchlist. Fetch failures are counted and
                 a high failure rate exits 1 — "no filings" and "could not
                 look" must never read the same.
  branch         create this run's branch (auto/<job>-<date>, or
                 dry-run/<job>-<date> in a shadow run) from origin/main.
  log            append this run's one-line outcome to the committed run log
                 (tracking/scheduled-run-log.md). Every run logs, quiet or
                 not, so each one ends in a merged record and a missed run is
                 a missing date.
  land           stage ONLY research/score paths, refuse if anything else (or
                 anything under tracking/live/) is staged, commit, push the
                 run's own branch (with retries), open the PR. Re-running it
                 after a failed push resumes from the existing commit.
                 `--hold` (tests failed) opens a draft PR that nothing merges.
  merge          wait for CI on that PR, squash-merge it, sync local main.
  notify         show one macOS notification (Dom, 2026-10-13: the in-app push
                 was skipped because the run's own window counted as active).
  release        drop the lock.

branch/land/merge exist so the unattended session needs no raw git or gh
write permission: the branch name, the staged paths and the PR merged are all
fixed here, not chosen by the model.

Names no order tool and sends nothing to the broker (rule 29). Imports
requests / yfinance / openpyxl lazily (CI minimal-env rule).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from run_home import RUN_FOLDER_REL, home_of                     # noqa: E402

# The main checkout holds what only exists on this Mac (the lock, tickets, the
# sentinel's memory). Runs work in RUN_FOLDER and share that state.
HOME = home_of(ROOT)
RUN_FOLDER = HOME / RUN_FOLDER_REL
LOCK_PATH = HOME / ".cache" / "scheduled-run.lock"
UNFINISHED = HOME / ".cache" / "unfinished-runs.json"
WORKBOOK_REL = "00-master/~$ai_supply_chain_scoring.xlsx"
EXIT_AGAIN = 75                 # preflight: not ready yet, run it again
CALL_SECONDS = 8 * 60           # one preflight call stays under a 10-minute limit
RETRY_SECONDS = 60
MAX_WAIT_HOURS = 3              # then the run is given up and reported
CLOSE_JOBS = {"daily-watch"}    # jobs that need the day's closing prices
CLOSE_MARGIN = 10 * 60
LOCK_MAX_AGE_HOURS = 4          # a crashed run must not block the next one forever
RUN_BRANCH_PREFIX = "auto/"     # every scheduled run's branch: auto/<job>-<date>
DRY_RUN_BRANCH_PREFIX = "dry-run/"  # shadow runs never share the live auto/* namespace
MAX_FETCH_FAILURE_RATE = 0.20   # above this the scan is treated as blocked
# Annual and quarterly reports (2026-12-18): AVGO's 10-K of 12-16 carried a
# new customer loan and a 49% distributor, and the scan did not list it.
REPORT_FORMS = {"10-K", "10-K/A", "10-Q", "10-Q/A",
                "20-F", "20-F/A", "40-F", "40-F/A"}
FILING_FORMS = {"8-K", "8-K/A", "6-K"} | REPORT_FORMS
EARNINGS_ITEM = "2.02"
LAND_PATHS = ["per-stock", "00-master", "tracking"]   # the only stageable roots
PRIVATE_PREFIX = "tracking/live/"
RUN_LOG = ROOT / "tracking" / "scheduled-run-log.md"
RUN_LOG_HEADER = (
    "# Scheduled run log\n\n"
    "One line per scheduled run (rule 37), written by "
    "`scripts/scheduled_run.py log`. Append-only.\n\n")
CI_WAIT_SECONDS = 20 * 60
# Shadow / dry-run (Phase 1 migration): a second host can replay a scheduled
# job without merging live auto/* PRs, pushing, opening PRs, or writing Notion.
DRY_RUN = False
BASE_REF = "origin/main"
DRY_RUN_ENV = "SCHEDULED_RUN_DRY_RUN"
_WE_OWN_DRY_ENV = False


# ── pure decisions (unit-tested) ────────────────────────────────────────────

def _alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        pass
    return True


def lock_is_live(lock: dict | None, now: dt.datetime,
                 max_age_hours: float = LOCK_MAX_AGE_HOURS) -> bool:
    """A lock blocks a new run only while it is younger than max_age_hours."""
    if not lock or "started" not in lock:
        return False
    if lock.get("pid") and not _alive(lock["pid"]):
        return False                 # a preflight that was killed part-way
    try:
        started = dt.datetime.fromisoformat(lock.get("seen") or lock["started"])
    except ValueError:
        return False
    return (now - started) < dt.timedelta(hours=max_age_hours)


# Status files the launchd executor's morning reconciliation rewrites in the
# main checkout every trading day (already sanitized, rule 29). They are not
# someone's unfinished work: the run carries them onto its branch and `land`
# commits them. Blocking on them refused every afternoon run (2026-10-13).
MACHINE_WRITTEN = frozenset({"tracking/live-status.json",
                             "tracking/live-vs-model.json"})


def git_problems(branch: str, modified: list[str], ahead: int) -> list[str]:
    """Why this checkout cannot host an unattended run (empty = fine)."""
    out = []
    modified = [m for m in modified if m not in MACHINE_WRITTEN]
    if branch != "main":
        out.append(f"checkout is on '{branch}', not main — another session is "
                   f"mid-work here")
    if modified:
        shown = ", ".join(modified[:5]) + (" …" if len(modified) > 5 else "")
        out.append(f"{len(modified)} tracked file(s) have uncommitted changes "
                   f"({shown})")
    if ahead:
        out.append(f"local main is {ahead} commit(s) ahead of origin/main "
                   f"(unpushed work)")
    return out


def open_run_prs(prs: list[dict]) -> list[str]:
    """Open PRs left behind by an earlier scheduled run."""
    return [f"#{p['number']} ({p['headRefName']})" for p in prs
            if str(p.get("headRefName", "")).startswith(RUN_BRANCH_PREFIX)]


def filings_in_window(recent: dict, start: dt.date, end: dt.date,
                      forms: set[str] = FILING_FORMS) -> list[dict]:
    """Filter a submissions-JSON `filings.recent` block to forms in [start, end]."""
    out = []
    cols = [recent.get(k, []) for k in
            ("form", "accessionNumber", "filingDate", "primaryDocument", "items")]
    for form, acc, fdate, doc, items in zip(*cols):
        if form not in forms:
            continue
        try:
            d = dt.date.fromisoformat(fdate)
        except (TypeError, ValueError):
            continue
        if start <= d <= end:
            item_list = [i.strip() for i in str(items or "").split(",") if i.strip()]
            out.append({"form": form, "date": fdate, "accession": acc,
                        "doc": doc, "items": item_list,
                        "earnings": EARNINGS_ITEM in item_list,
                        "report": form in REPORT_FORMS})
    return out


def names_with_reports(filings: list[dict]) -> list[str]:
    """Names that filed an annual or quarterly report in the window."""
    return sorted({f["ticker"] for f in filings if f.get("report")})


def scan_blocked(n_attempted: int, n_failed: int,
                 max_rate: float = MAX_FETCH_FAILURE_RATE) -> bool:
    """True when too many lookups failed for the result to mean anything."""
    if n_attempted == 0:
        return True
    return (n_failed / n_attempted) > max_rate


def staged_violations(paths: list[str]) -> list[str]:
    """Staged files a scheduled run must never commit (empty = fine)."""
    ok_roots = tuple(r + "/" for r in LAND_PATHS)
    return sorted(p for p in paths
                  if (p + "/").startswith(PRIVATE_PREFIX)
                  or not p.startswith(ok_roots))


def run_branch(lock: dict | None) -> str | None:
    """The one branch this run may create. Live runs use auto/*; dry-run
    uses dry-run/* so a later live preflight cannot treat shadow commits as
    a stranded run and merge them."""
    if not lock or not lock.get("job") or not lock.get("started"):
        return None
    if lock.get("branch"):
        return lock["branch"]
    job = "".join(c for c in str(lock["job"]) if c.isalnum() or c == "-")
    prefix = DRY_RUN_BRANCH_PREFIX if lock.get("dry_run") else RUN_BRANCH_PREFIX
    return f"{prefix}{job}-{str(lock['started'])[:10]}"


def run_log_line(lock: dict | None, text: str) -> str | None:
    """`- **<date>** (<job>) — <text>` for this run, or None without a lock.
    The text is flattened to one line so the file stays one line per run."""
    if not lock or not lock.get("job") or not lock.get("started"):
        return None
    flat = " ".join(str(text).split())
    if not flat:
        return None
    return f"- **{str(lock['started'])[:10]}** ({lock['job']}) — {flat}"


# Interrupted landings (2026-11-06). The 2026-11-04 run's push was cut off when
# the Mac slept; `land` could not be re-run once its commit existed, the
# checkout stayed on the run branch, and the next two runs refused at
# preflight. Now `land` resumes, pushes retry, and preflight finishes a
# stranded run's landing before it checks anything else.
HOLD_TRAILER = "Scheduled-run: hold"   # a run that chose not to merge (test failure)
PUSH_TIMEOUT = 300
PUSH_RETRY_DELAYS = (15, 60)
MAX_BRANCH_UPDATES = 3      # times one merge may re-sync a branch with main


def land_action(staged: list[str], ahead: int) -> str:
    """'commit' new work; 'resume' an earlier land whose commit exists but
    never reached its PR; 'nothing' when there is no work at all."""
    if staged:
        return "commit"
    return "resume" if ahead > 0 else "nothing"


def retry(attempt, delays=PUSH_RETRY_DELAYS, sleep=time.sleep) -> tuple[int, str]:
    """Call attempt() until it returns rc 0, sleeping each delay in turn
    between tries. Returns the last (rc, output)."""
    rc, out = attempt()
    for delay in delays:
        if rc == 0:
            break
        sleep(delay)
        rc, out = attempt()
    return rc, out


def ci_state(checks: str) -> str:
    """'fail', 'pass' or 'pending' from `gh pr checks` output."""
    if "fail" in checks:
        return "fail"
    if "pass" in checks and "pending" not in checks:
        return "pass"
    return "pending"


def is_held(message: str) -> bool:
    return HOLD_TRAILER in str(message)


DRY_RUN_TRAILER = "Dry-run: true"


def is_dry_run_commit(message: str) -> bool:
    return DRY_RUN_TRAILER in str(message)


def stranded_plan(branch: str, modified: list[str], ahead: int,
                  pr: dict | None, held: bool) -> tuple[str, str]:
    """What preflight does with a checkout left on an earlier run's branch.

    none    — not on a run branch; the ordinary checks decide.
    open_pr — committed work never reached GitHub: push it and open its PR.
    merge   — its PR is open: merge it once CI passes.
    return  — nothing left to land: go back to main.
    refuse  — a person has to look (the reason says why).
    Only work `land` already committed and vetted is ever landed; uncommitted
    work, a deliberate hold or a closed PR stays with Dom."""
    if not branch.startswith(RUN_BRANCH_PREFIX):
        return "none", ""
    dirty = [m for m in modified if m not in MACHINE_WRITTEN]
    if dirty:
        return "refuse", (f"earlier run {branch} stopped with uncommitted work "
                          f"({', '.join(dirty[:5])})")
    if held:
        return "refuse", f"earlier run {branch} was held on purpose (test failure)"
    if pr:
        state = str(pr.get("state", "")).upper()
        if state == "MERGED":
            return "return", f"#{pr.get('number')} already merged"
        if state != "OPEN":
            return "refuse", f"earlier run's PR #{pr.get('number')} was closed unmerged"
        if pr.get("isDraft"):
            return "refuse", f"earlier run's PR #{pr.get('number')} is held as a draft"
        return "merge", f"#{pr.get('number')} open"
    if ahead <= 0:
        return "return", "run branch has no commits"
    return "open_pr", f"{ahead} commit(s) never reached GitHub"


# ── side-effecting shell ────────────────────────────────────────────────────

def _run(cmd: list[str], timeout: int = 60,
         cwd: Path | None = None) -> tuple[int, str]:
    try:
        p = subprocess.run(cmd, cwd=cwd or ROOT, capture_output=True, text=True,
                           timeout=timeout)
        return p.returncode, (p.stdout + p.stderr).strip()
    except (OSError, subprocess.TimeoutExpired) as e:
        return 1, str(e)


def _utcnow() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


def seconds_until_close(job: str, now_et: dt.datetime) -> int:
    """How long a closing-price job should wait. Only during New York trading
    hours: before the open, the run is catching up on the previous session.
    (2026-12-03: the laptop was on Eastern time and the watch ran before the
    close.)"""
    from trading_calendar import close_utc, is_trading_day
    if job not in CLOSE_JOBS or not is_trading_day(now_et.date()):
        return 0
    if (now_et.hour, now_et.minute) < (9, 30):
        return 0
    ready = close_utc(now_et.date()) + dt.timedelta(seconds=CLOSE_MARGIN)
    return max(0, int((ready - now_et).total_seconds()))


def _write_lock(lock: dict) -> None:
    """Replace the lock in one step, so no reader ever finds half a file."""
    tmp = LOCK_PATH.with_name("run-guard.tmp")
    with tmp.open("w") as f:
        json.dump(lock, f, indent=2)
    os.replace(tmp, LOCK_PATH)


def take_lock(job: str, now: dt.datetime) -> bool:
    """Take the lock, or return False if a live run has it. Only one process
    looks and writes at a time: checking first and writing later let two jobs
    both start on 2026-10-23."""
    import fcntl
    LOCK_PATH.parent.mkdir(parents=True, exist_ok=True)
    with LOCK_PATH.with_name("run-guard").open("w") as guard:
        fcntl.flock(guard, fcntl.LOCK_EX)
        if LOCK_PATH.exists() and lock_is_live(_read_lock(), now):
            return False
        lock = {"job": job, "started": now.isoformat(timespec="seconds"),
                "pid": os.getpid()}
        if dry_run_active():
            lock["dry_run"] = True
            lock["base_ref"] = active_base_ref()
        _write_lock(lock)
    return True


def _update_lock(**fields) -> None:
    """Record something about this run and show it is still alive."""
    lock = _read_lock()
    if lock:
        lock.update(fields, seen=dt.datetime.now().isoformat(timespec="seconds"))
        _write_lock(lock)


def _read_lock() -> dict | None:
    try:
        return json.loads(LOCK_PATH.read_text())
    except (OSError, ValueError):
        return None


def _check_sec() -> str | None:
    try:
        from common import sec_get
        r = sec_get("https://data.sec.gov/submissions/CIK0001045810.json",
                    host_data_sec=True)
        if "filings" not in r.json():
            return "SEC EDGAR answered but without filing data"
    except Exception as e:                       # noqa: BLE001 — report, don't trace
        return f"SEC EDGAR unreachable ({type(e).__name__}: {str(e)[:120]})"
    return None


def _check_yahoo() -> str | None:
    try:
        import yfinance as yf
        # one name coming back empty is a Yahoo hiccup, not an outage
        if not any(len(yf.Ticker(t).history(period="5d"))
                   for t in ("NVDA", "MSFT", "SPY")):
            return "Yahoo Finance returned no price rows"
    except Exception as e:                       # noqa: BLE001
        return f"Yahoo Finance unreachable ({type(e).__name__}: {str(e)[:120]})"
    return None


def _load_unfinished() -> list[dict]:
    try:
        return json.loads(UNFINISHED.read_text())
    except (OSError, ValueError):
        return []


def _save_unfinished(items: list[dict]) -> None:
    UNFINISHED.parent.mkdir(parents=True, exist_ok=True)
    UNFINISHED.write_text(json.dumps(items, indent=2, ensure_ascii=False) + "\n")


def _build_run_folder() -> str:
    """Make sure the runs' clone exists. Returns a problem, or ''."""
    if not (RUN_FOLDER / ".git").exists():
        RUN_FOLDER.parent.mkdir(parents=True, exist_ok=True)
        rc, url = _run(["git", "remote", "get-url", "origin"], cwd=HOME)
        if rc:
            return f"main checkout has no origin remote ({url[:120]})"
        rc, out = _run(["git", "clone", "-q", "--no-tags", url, str(RUN_FOLDER)],
                       timeout=600, cwd=HOME)
        if rc:
            return f"could not create the run folder ({out[:160]})"
        for key in ("user.name", "user.email"):
            rc, val = _run(["git", "-C", str(HOME), "config", key])
            if not rc and val:
                _run(["git", "-C", str(RUN_FOLDER), "config", key, val])
    return ""


def _bring_status_files() -> None:
    """The executor writes these in the main checkout; the run commits them."""
    for rel in MACHINE_WRITTEN:
        if (HOME / rel).exists():
            (RUN_FOLDER / rel).write_bytes((HOME / rel).read_bytes())


def _set_aside(why: str) -> dict:
    """Keep what a dead run left in the folder on a branch of its own, on this
    Mac only: nobody has checked it, so it is never pushed."""
    name = _current_branch()
    _run(["git", "checkout", "-q", "--", *sorted(MACHINE_WRITTEN)])
    _run(["git", "add", "-A"])
    _, staged = _run(["git", "diff", "--cached", "--name-only"])
    if staged:
        name = f"aside/{name.split('/')[-1]}-{_utcnow():%Y%m%d%H%M%S}"
        _run(["git", "checkout", "-q", "-b", name])
        _run(["git", "commit", "-q", "--no-verify", "-m",
              f"Set aside: {why}\n\n{HOLD_TRAILER}"])
    return {"branch": name, "pr": None, "why": why, "files": staged.splitlines()[:20]}


def _sweep_open_prs(items: list[dict]) -> tuple[list[str], list[dict], str]:
    """Merge every earlier run's PR that is good; list the rest. Returns
    (merged, unfinished, problem reaching GitHub)."""
    rc, out = _run(["gh", "pr", "list", "--state", "open", "--json",
                    "number,headRefName,isDraft,isCrossRepository"])
    if rc:
        return [], items, f"GitHub CLI not usable ({out[:120]})"
    merged: list[str] = []
    prs = [p for p in _ours(json.loads(out or "[]"))
           if str(p.get("headRefName", "")).startswith(RUN_BRANCH_PREFIX)]
    items = [i for i in items if not i.get("pr")
             or i["pr"] in {p["number"] for p in prs}]
    known = {i.get("pr"): i for i in items}
    for p in prs:
        why = ("its tests failed, so it was held" if p.get("isDraft")
               else _unsafe_files(p["number"]) or _merge_pr(p["number"], 180))
        if not why:
            merged.append(f"merged #{p['number']}")
            items = [i for i in items if i.get("pr") != p["number"]]
        elif p["number"] in known:
            known[p["number"]]["why"] = why
        else:
            items.append({"branch": p["headRefName"], "pr": p["number"], "why": why})
    return merged, items, ""


def configure_run(*, dry_run: bool = False, base_ref: str | None = None) -> str | None:
    """Set dry-run / base-ref for this process. Returns a problem, or None."""
    global DRY_RUN, BASE_REF, _WE_OWN_DRY_ENV
    env_on = os.environ.get(DRY_RUN_ENV) == "1"
    user_exported = env_on and not _WE_OWN_DRY_ENV
    DRY_RUN = bool(dry_run) or user_exported
    if base_ref and not DRY_RUN:
        return "--base-ref requires --dry-run"
    BASE_REF = base_ref or "origin/main"
    if DRY_RUN:
        if not env_on:
            os.environ[DRY_RUN_ENV] = "1"
            _WE_OWN_DRY_ENV = True
    elif _WE_OWN_DRY_ENV:
        os.environ.pop(DRY_RUN_ENV, None)
        _WE_OWN_DRY_ENV = False
    return None


def _lock_is_live_now(lock: dict | None) -> bool:
    return lock_is_live(lock, dt.datetime.now())


def dry_run_active() -> bool:
    """True for --dry-run, an exported SCHEDULED_RUN_DRY_RUN=1, or a live
    dry-run lock. A stale/crashed dry-run lock is ignored."""
    if DRY_RUN or os.environ.get(DRY_RUN_ENV) == "1":
        return True
    lock = _read_lock()
    return bool(lock and lock.get("dry_run") and _lock_is_live_now(lock))


def active_base_ref() -> str:
    """Pinned base for this process: CLI/env first, then the live lock."""
    if BASE_REF and BASE_REF != "origin/main":
        return BASE_REF
    lock = _read_lock()
    if (lock and lock.get("base_ref") and lock.get("dry_run")
            and _lock_is_live_now(lock)):
        return str(lock["base_ref"])
    return BASE_REF or "origin/main"


def _looks_like_sha(ref: str) -> bool:
    return bool(ref) and all(c in "0123456789abcdef" for c in ref.lower()) and len(ref) >= 7


def resolve_base_ref(ref: str) -> tuple[str, str]:
    """Commit SHA for `ref`. Fetches origin first so `--base-ref main` cannot
    pin a stale local main. ('', problem) when the ref cannot be resolved."""
    _run(["git", "fetch", "-q", "origin"], timeout=120)
    candidates = []
    if ref in ("main", "origin/main"):
        candidates = ["origin/main"]
    elif not _looks_like_sha(ref) and not ref.startswith("origin/"):
        candidates = [f"origin/{ref}", ref]
    else:
        candidates = [ref]
    for cand in candidates:
        rc, sha = _run(["git", "rev-parse", "--verify", f"{cand}^{{commit}}"])
        if rc == 0 and sha.strip():
            return sha.strip().splitlines()[0], ""
    rc, _ = _run(["git", "fetch", "-q", "origin", ref], timeout=120)
    if rc == 0:
        rc, sha = _run(["git", "rev-parse", "--verify", "FETCH_HEAD^{commit}"])
        if rc == 0 and sha.strip() and ref not in ("main", "origin/main"):
            return sha.strip().splitlines()[0], ""
    return "", f"could not resolve base ref {ref!r}"


def _fatal_preflight(problem: str) -> bool:
    return (problem.startswith("could not resolve base ref")
            or problem.startswith("dry-run will not reset"))


def _dry_run_head() -> str | None:
    """SHA of the current dry-run branch, or None if this folder is not on one."""
    if ROOT.resolve() != RUN_FOLDER.resolve():
        return None
    if not str(_current_branch()).startswith(DRY_RUN_BRANCH_PREFIX):
        return None
    rc, sha = _run(["git", "rev-parse", "HEAD"])
    return sha.strip() if rc == 0 and sha.strip() else None


def _discard_dry_run_branch() -> str | None:
    """Leave a local dry-run/* branch and return the run folder to main.
    Never pushes. Returns the discarded commit SHA, if any."""
    sha = _dry_run_head()
    if not sha:
        return None
    branch = _current_branch()
    _run(["git", "checkout", "-q", "-f", "-B", "main", "origin/main"])
    _run(["git", "branch", "-D", branch])
    return sha


def _ready_folder() -> tuple[list[str], list[dict], str]:
    """Land or set aside what is in the run folder and reset it to the latest
    main. Returns (recovered, unfinished, problem)."""
    problem = _build_run_folder()
    if problem:
        return [], _load_unfinished(), problem
    rc, out = _run(["git", "fetch", "-q", "origin", "main"], timeout=120)
    if rc:
        return [], _load_unfinished(), f"git fetch failed ({out[:120]})"
    items = _load_unfinished()
    recovered: list[str] = []
    current = _current_branch()
    if dry_run_active():
        # Never recover_stranded or _sweep_open_prs: those push and merge
        # live auto/* PRs. Never reset a cut-off live run either.
        if str(current).startswith(RUN_BRANCH_PREFIX):
            return [], items, (f"dry-run will not reset a live run branch "
                               f"({current})")
        if str(current).startswith(DRY_RUN_BRANCH_PREFIX):
            _discard_dry_run_branch()
        _, left = _run(["git", "status", "--porcelain"])
        left = [ln for ln in left.splitlines() if ln[2:].strip() not in MACHINE_WRITTEN]
        if left:
            items.append(_set_aside("files left uncommitted"))
            _save_unfinished(items)
    else:
        if str(current).startswith(DRY_RUN_BRANCH_PREFIX):
            # Shadow leftovers are local only: drop them, never push or merge.
            _discard_dry_run_branch()
        recovered, stuck = recover_stranded()
        _, left = _run(["git", "status", "--porcelain"])
        left = [ln for ln in left.splitlines() if ln[2:].strip() not in MACHINE_WRITTEN]
        if stuck or left:
            items.append(_set_aside("; ".join(stuck) or "files left uncommitted"))
            _save_unfinished(items)
        merged, items, problem = _sweep_open_prs(items)
        # an aside entry for a branch whose PR is listed too would say it twice
        with_pr = {i["branch"] for i in items if i.get("pr")}
        items = [i for i in items if i.get("pr") or i["branch"] not in with_pr]
        _save_unfinished(items)
        if problem:
            return recovered, items, problem
        recovered = recovered + merged
    _run(["git", "fetch", "-q", "origin", "main"], timeout=120)
    target = "origin/main"
    pin = active_base_ref()
    if dry_run_active() and pin != "origin/main":
        sha, problem = resolve_base_ref(pin)
        if problem:
            return recovered, items, problem
        target = sha
    rc, out = _run(["git", "checkout", "-q", "-f", "-B", "main", target])
    if rc:
        return recovered, items, f"could not reset the run folder ({out[:120]})"
    _bring_status_files()
    return recovered, items, ""


def sync_home() -> str:
    """Bring the main checkout up to date, because the morning executor reads
    Targets there. Someone else's work is left alone. Returns a note, or ''."""
    def git(*args):
        return _run(["git", *args], timeout=120, cwd=HOME)
    if HOME == ROOT:
        return ""
    if (HOME / WORKBOOK_REL).exists():
        return "main checkout not updated: the scoring workbook is open in Excel"
    git("fetch", "-q", "origin", "main")
    _, branch = git("rev-parse", "--abbrev-ref", "HEAD")
    _, status = git("status", "--porcelain", "--untracked-files=no")
    modified = [ln.split(maxsplit=1)[1] for ln in status.splitlines()
                if len(ln.split(maxsplit=1)) == 2]
    _, ahead = git("rev-list", "--count", "origin/main..main")
    busy = git_problems(branch, modified, int(ahead) if ahead.isdigit() else 0)
    if busy:
        return "main checkout not updated: " + "; ".join(busy)
    saved = {m: (HOME / m).read_bytes() for m in modified}
    if saved:
        git("checkout", "-q", "--", *saved)
    rc, out = git("merge", "-q", "--ff-only", "origin/main")
    for rel, data in saved.items():
        (HOME / rel).write_bytes(data)
    return f"main checkout not updated: {out[:120]}" if rc else ""


def _wait_state(job: str) -> Path:
    return HOME / ".cache" / f"waiting-{run_branch({'job': job, 'started': 'x'})[5:-2]}.json"


def _give_up_at(job: str) -> dt.datetime:
    """When this run stops trying. Remembered across calls; an old record
    belongs to an earlier day's run."""
    path, now = _wait_state(job), _utcnow()
    try:
        until = dt.datetime.fromisoformat(json.loads(path.read_text())["until"])
        if until > now - dt.timedelta(hours=1):
            return until
    except (OSError, ValueError, KeyError):
        pass
    until = now + dt.timedelta(hours=MAX_WAIT_HOURS)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"until": until.isoformat()}))
    return until


def _attempt(job: str) -> tuple[dict | None, list[str]]:
    """One try at getting ready. Returns (result, []) holding the lock, or
    (None, problems) without it."""
    global ROOT
    if not take_lock(job, dt.datetime.now()):
        lock = _read_lock() or {}
        return None, [f"waiting for {lock.get('job')} to finish "
                      f"(running since {lock.get('started')})"]
    ok, caller_root = False, ROOT
    try:
        problems = [m for m in (_check_sec(), _check_yahoo()) if m]
        if problems:
            return None, problems
        ROOT = RUN_FOLDER
        recovered, unfinished, problem = _ready_folder()
        if problem:
            return None, [problem]
        note = "" if dry_run_active() else sync_home()
        _update_lock(pid=None)          # from here the lock is the session's
        ok = True
        result = {"ok": True, "job": job, "folder": str(RUN_FOLDER),
                  "date": f"{dt.datetime.now():%Y-%m-%d}", "recovered": recovered,
                  "unfinished": unfinished, "note": note}
        if dry_run_active():
            result["dry_run"] = True
            result["base_ref"] = active_base_ref()
        return result, []
    finally:
        ROOT = caller_root
        if not ok:
            LOCK_PATH.unlink(missing_ok=True)


def preflight(job: str, now_et: dt.datetime | None = None) -> int:
    from zoneinfo import ZoneInfo
    call_ends = _utcnow() + dt.timedelta(seconds=CALL_SECONDS)

    def again(waiting: list[str]) -> int:
        print(json.dumps({"ok": False, "job": job, "waiting_for": waiting,
                          "next": "run the same preflight command again"},
                         indent=2, ensure_ascii=False))
        return EXIT_AGAIN

    to_close = seconds_until_close(
        job, now_et or _utcnow().astimezone(ZoneInfo("America/New_York")))
    if to_close:
        time.sleep(min(to_close, CALL_SECONDS))
        if to_close > CALL_SECONDS:
            return again([f"New York closes in {to_close // 60} minutes"])
        call_ends = _utcnow() + dt.timedelta(seconds=RETRY_SECONDS)
    give_up = _give_up_at(job)
    while True:
        result, problems = _attempt(job)
        if result:
            _wait_state(job).unlink(missing_ok=True)
            print(json.dumps(result, indent=2, ensure_ascii=False))
            return 0
        if any(_fatal_preflight(p) for p in problems):
            _wait_state(job).unlink(missing_ok=True)
            print(json.dumps({"ok": False, "job": job, "problems": problems},
                             indent=2, ensure_ascii=False))
            return 1
        if _utcnow() >= give_up:
            _wait_state(job).unlink(missing_ok=True)
            print(json.dumps({"ok": False, "job": job, "problems": problems,
                              "tried_for_hours": MAX_WAIT_HOURS},
                             indent=2, ensure_ascii=False))
            return 1
        if _utcnow() + dt.timedelta(seconds=RETRY_SECONDS) > call_ends:
            return again(problems)
        time.sleep(RETRY_SECONDS)


def resolved(branch_name: str) -> int:
    """Close the books on an unfinished run. Its commits stay where they are."""
    if not branch_name.startswith((RUN_BRANCH_PREFIX, DRY_RUN_BRANCH_PREFIX, "aside/")):
        return _fail(f"{branch_name} is not a scheduled run's branch")
    items = _load_unfinished()
    if not dry_run_active():
        for i in items:
            if i["branch"] == branch_name and i.get("pr"):
                rc, out = _run(["gh", "pr", "close", str(i["pr"]), "--comment",
                                "Closed by a later scheduled run, which redid this "
                                "work or found it no longer needed."])
                if rc:
                    return _fail(f"could not close #{i['pr']}: {out[:120]}")
    _save_unfinished([i for i in items if i["branch"] != branch_name])
    out = {"ok": True, "resolved": branch_name}
    if dry_run_active():
        out["dry_run"] = True
        out["closed_pr"] = False
    print(json.dumps(out))
    return 0


def _scope(kind: str) -> list[str]:
    if kind == "watch":
        import earnings_sentinel as es
        return es.build_scope(es._holdings(),
                              es.latest_ranked_rows(es.SCORE_HISTORY))
    from openpyxl import load_workbook
    ws = load_workbook(ROOT / "00-master" / "ai_supply_chain_scoring.xlsx",
                       read_only=True, data_only=True)["Watchlist"]
    out = []
    for (t,) in ws.iter_rows(min_row=2, max_col=1, values_only=True):
        if not t:
            break
        out.append(str(t).strip().upper())
    return out


def scan_filings(scope: str, days: int, out_path: str | None) -> int:
    from common import cik_for, sec_get
    end = dt.date.today()
    start = end - dt.timedelta(days=days)
    tickers = _scope(scope)
    filings, no_cik, failed = [], [], []
    for t in tickers:
        if "." in t:                    # foreign local line: no EDGAR filings
            no_cik.append(t)
            continue
        cik = cik_for(t)
        if not cik:
            no_cik.append(t)
            continue
        try:
            data = sec_get(f"https://data.sec.gov/submissions/CIK{cik}.json",
                           host_data_sec=True).json()
        except Exception as e:                    # noqa: BLE001
            failed.append({"ticker": t, "error": f"{type(e).__name__}: {str(e)[:80]}"})
            continue
        for f in filings_in_window(data.get("filings", {}).get("recent", {}),
                                   start, end):
            acc = f["accession"].replace("-", "")
            f.update(ticker=t, url=(f"https://www.sec.gov/Archives/edgar/data/"
                                    f"{int(cik)}/{acc}/{f['doc']}"))
            filings.append(f)
        time.sleep(0.02)
    attempted = len(tickers) - len(no_cik)
    report = {"scope": scope, "from": start.isoformat(), "to": end.isoformat(),
              "tickers": len(tickers), "attempted": attempted,
              "filings": sorted(filings, key=lambda f: (f["date"], f["ticker"])),
              "earnings": sorted({f["ticker"] for f in filings if f["earnings"]}),
              "reports": names_with_reports(filings),
              "no_edgar": no_cik, "failed": failed,
              "blocked": scan_blocked(attempted, len(failed))}
    text = json.dumps(report, indent=2)
    if out_path:
        Path(out_path).write_text(text + "\n")
        print(f"{len(filings)} filings from {attempted} names "
              f"({len(report['reports'])} with an annual or quarterly report, "
              f"{len(failed)} lookups failed, {len(no_cik)} not on EDGAR) "
              f"→ {out_path}")
    else:
        print(text)
    if report["blocked"]:
        print("SCAN BLOCKED: too many SEC lookups failed — do not report this "
              "window as quiet", file=sys.stderr)
        return 1
    return 0


def _fail(msg: str) -> int:
    print(json.dumps({"ok": False, "problem": msg}, indent=2, ensure_ascii=False))
    return 1


def _current_branch() -> str:
    return _run(["git", "rev-parse", "--abbrev-ref", "HEAD"])[1]


def _branch_taken(name: str) -> bool:
    local, _ = _run(["git", "rev-parse", "-q", "--verify", f"refs/heads/{name}"])
    _, remote = _run(["git", "ls-remote", "--heads", "origin", name])
    return local == 0 or bool(remote)


def branch() -> int:
    lock = _read_lock()
    if dry_run_active() and lock and not lock.get("dry_run"):
        return _fail("dry-run cannot branch from a live lock")
    base = run_branch(lock)
    if not base:
        return _fail("no lock — run preflight first")
    if ROOT.resolve() != RUN_FOLDER.resolve():
        return _fail(f"not in the runs' own folder — cd {RUN_FOLDER} first")
    name = next(n for n in [base] + [f"{base}-{i}" for i in range(2, 50)]
                if not _branch_taken(n))
    start = "origin/main"
    pin = active_base_ref()
    if dry_run_active() and pin != "origin/main":
        sha, problem = resolve_base_ref(pin)
        if problem:
            return _fail(problem)
        start = sha
    rc, out = _run(["git", "checkout", "-b", name, start])
    if rc:
        return _fail(f"could not create {name}: {out[:160]}")
    _update_lock(branch=name)
    print(json.dumps({"ok": True, "branch": name}))
    return 0


def log(text: str) -> int:
    lock = _read_lock()
    name = run_branch(lock)
    if not name or _current_branch() != name:
        return _fail(f"not on this run's branch ({name}) — run branch first")
    line = run_log_line(lock, text)
    if not line:
        return _fail("nothing to log")
    body = RUN_LOG.read_text() if RUN_LOG.exists() else RUN_LOG_HEADER
    RUN_LOG.write_text(body.rstrip("\n") + "\n" + line + "\n")
    print(json.dumps({"ok": True, "logged": line}, ensure_ascii=False))
    return 0


def _ahead_of_origin() -> int:
    _, n = _run(["git", "rev-list", "--count", "origin/main..HEAD"])
    return int(n) if n.isdigit() else 0


def _push(name: str) -> tuple[int, str]:
    """Push HEAD to the run's branch, retrying: a push cut off by sleep or a
    network blip often lands seconds later, and re-pushing is idempotent."""
    return retry(lambda: _run(["git", "push", "-u", "origin",
                               f"HEAD:refs/heads/{name}"], timeout=PUSH_TIMEOUT))


def _ours(prs: list[dict]) -> list[dict]:
    """Only PRs whose branch lives in this repository. The repo is public, so
    anyone can open one from a fork, with any branch name."""
    return [p for p in prs if p.get("isCrossRepository") is False]


def _unsafe_files(pr: int) -> str:
    """Why a PR's files rule out an unattended merge, or ''."""
    rc, out = _run(["gh", "pr", "diff", str(pr), "--name-only"], timeout=120)
    if rc:
        return f"could not list its files ({out[:120]})"
    bad = staged_violations([ln for ln in out.splitlines() if ln.strip()])
    return f"it changes files a run never lands: {', '.join(bad[:5])}" if bad else ""


def _find_pr(name: str) -> dict | None:
    """The newest PR for a run branch, in any state, or None."""
    rc, out = _run(["gh", "pr", "list", "--head", name, "--state", "all",
                    "--json", "number,state,isDraft,isCrossRepository"])
    if rc:
        return None
    try:
        prs = _ours(json.loads(out or "[]"))
    except ValueError:
        return None
    return prs[0] if prs else None


def _open_pr(name: str, title: str, body: str | None, body_file: str | None,
             draft: bool) -> tuple[int | None, str]:
    """Reuse the branch's open PR or create one. Returns (number, problem)."""
    pr = _find_pr(name)
    if pr and str(pr.get("state", "")).upper() == "OPEN":
        return pr.get("number"), ""
    cmd = ["gh", "pr", "create", "--head", name, "--base", "main",
           "--title", title[:120]]
    cmd += ["--body-file", body_file] if body_file else ["--body", body or title]
    if draft:
        cmd.append("--draft")
    rc, out = retry(lambda: _run(cmd, timeout=120))
    if rc:
        return None, f"PR not created: {out[:160]}"
    pr = _find_pr(name)
    return (pr or {}).get("number"), ""


def _wait_ci(pr: int, seconds: int = CI_WAIT_SECONDS) -> str:
    """'pass', 'fail' or 'pending' (CI still running at the deadline)."""
    deadline = time.time() + seconds
    while True:
        _, checks = _run(["gh", "pr", "checks", str(pr)])
        state = ci_state(checks)
        if state != "pending" or time.time() > deadline:
            return state
        time.sleep(10)


def _pr_status(pr: int) -> dict:
    """{'state': OPEN|MERGED|CLOSED, 'mergeStateStatus': BEHIND|CLEAN|...}."""
    rc, out = _run(["gh", "pr", "view", str(pr), "--json",
                    "state,mergeStateStatus"])
    try:
        return json.loads(out) if rc == 0 else {}
    except ValueError:
        return {}


def _try_merge(pr: int) -> tuple[int, str]:
    """One squash-merge attempt. gh merges on GitHub first and only then
    switches branches locally; that second step can fail on the reconciliation
    files although the PR is merged, so GitHub's state decides."""
    rc, out = _run(["gh", "pr", "merge", str(pr), "--squash",
                    "--delete-branch"], timeout=180)
    if rc and _pr_status(pr).get("state") == "MERGED":
        return 0, out
    return rc, out


def _merge_pr(pr: int, ci_wait: int = CI_WAIT_SECONDS) -> str:
    """Squash-merge once CI passes. Returns a problem, or '' on success.

    main requires an up-to-date branch, and the daily series PR moves main
    several times a day. A branch that fell behind is updated from main and
    must pass CI again before it merges (2026-12-13: PR #456 sat unmerged for
    four days and blocked every scheduled run). A conflict is left for a person.
    """
    updates = 0
    while True:
        state = _wait_ci(pr, ci_wait)
        if state == "fail":
            return f"CI failed on PR #{pr} — left open"
        if state != "pass":
            return f"CI did not finish on PR #{pr} — left open"
        if _pr_status(pr).get("mergeStateStatus") != "BEHIND":
            break
        if updates >= MAX_BRANCH_UPDATES:
            return (f"PR #{pr} still behind main after {updates} updates "
                    "— left open")
        rc, out = _run(["gh", "pr", "update-branch", str(pr)], timeout=120)
        if rc:
            return f"could not update PR #{pr} from main: {out[:160]}"
        updates += 1
        time.sleep(15)      # let GitHub register the new head's checks
    rc, out = retry(lambda: _try_merge(pr))
    return f"merge failed: {out[:160]}" if rc else ""


def _return_to_main(name: str) -> str:
    """Leave a landed run branch for an up-to-date main. Returns a problem or ''.
    The executor's reconciliation files ride along (MACHINE_WRITTEN)."""
    _run(["git", "fetch", "origin", "main"], timeout=120)
    rc, _ = _run(["git", "merge-base", "--is-ancestor", "main", "origin/main"])
    if rc:
        return "local main has commits origin/main does not (unpushed work)"
    rc, out = _run(["git", "checkout", "-B", "main", "origin/main"])
    if rc:
        return f"could not return to main: {out[:120]}"
    _run(["git", "branch", "-D", name])
    return ""


def recover_stranded() -> tuple[list[str], list[str]]:
    """Finish an earlier run that committed its work but was cut off before
    it merged (sleep, network). Returns (what was done, problems)."""
    done: list[str] = []
    branch = _current_branch()
    if not branch.startswith(RUN_BRANCH_PREFIX):
        return done, []
    _, status = _run(["git", "status", "--porcelain", "--untracked-files=no"])
    modified = [ln.split(maxsplit=1)[1] for ln in status.splitlines()
                if len(ln.split(maxsplit=1)) == 2]
    rc, out = _run(["git", "fetch", "origin", "main"], timeout=120)
    if rc:
        return done, [f"git fetch failed ({out[:120]})"]
    _, msg = _run(["git", "log", "-1", "--format=%B"])
    if is_dry_run_commit(msg):
        return done, [f"earlier run {branch} was a dry-run shadow commit"]
    pr = _find_pr(branch)
    action, why = stranded_plan(branch, modified, _ahead_of_origin(), pr,
                                is_held(msg))
    if action == "refuse":
        return done, [why]
    number = (pr or {}).get("number")
    if action == "open_pr":
        rc, out = _push(branch)
        if rc:
            return done, [f"could not push earlier run {branch}: {out[:120]}"]
        title = msg.strip().splitlines()[0] if msg.strip() else branch
        body = (msg.strip() + "\n\nLanded by the next scheduled run's preflight: "
                "the original run committed this work but was cut off before "
                "it merged.")
        number, problem = _open_pr(branch, title, body, None, draft=False)
        if problem or not number:
            return done, [problem or f"PR for {branch} not found after create"]
        done.append(f"pushed {branch} and opened #{number}")
        action = "merge"
    if action == "merge":
        problem = _merge_pr(number)
        if problem:
            return done, [f"earlier run {branch}: {problem}"]
        done.append(f"merged #{number}")
    problem = _return_to_main(branch)
    if problem:
        return done, [problem]
    done.append(f"returned from {branch} to main")
    return done, []


def land(message: str, body_file: str | None, hold: bool = False) -> int:
    lock = _read_lock()
    name = run_branch(lock)
    if not name or _current_branch() != name:
        return _fail(f"not on this run's branch ({name})")
    shadow = dry_run_active() or str(name).startswith(DRY_RUN_BRANCH_PREFIX)
    if shadow and str(name).startswith(RUN_BRANCH_PREFIX):
        return _fail("dry-run must not land on a live auto/* branch")
    # git stages nothing at all if one of the named folders is missing
    _run(["git", "add", "--", *[p for p in LAND_PATHS if (ROOT / p).exists()]])
    _, staged = _run(["git", "diff", "--cached", "--name-only"])
    paths = [p for p in staged.splitlines() if p.strip()]
    bad = staged_violations(paths)
    if bad:
        _run(["git", "reset", "-q"])
        return _fail("refusing to commit: " + ", ".join(bad[:8]))
    action = land_action(paths, _ahead_of_origin())
    if action == "nothing":
        return _fail("nothing to commit")
    if action == "commit":
        full = f"{message}\n\n{HOLD_TRAILER}" if hold else message
        if shadow:
            full = f"{full}\n\n{DRY_RUN_TRAILER}"
        rc, out = _run(["git", "commit", "-q", "-m", full])
        if rc:
            return _fail(f"commit failed: {out[:160]}")
    if shadow:
        print(json.dumps({"ok": True, "dry_run": True, "pr": None,
                          "files": len(paths), "resumed": action == "resume",
                          "held": hold, "pushed": False}))
        return 0
    rc, out = _push(name)
    if rc:
        return _fail(f"push failed after retries: {out[:160]} — re-run land; "
                     f"it resumes from the existing commit")
    number, problem = _open_pr(name, message.splitlines()[0], message, body_file,
                               draft=hold)
    if problem:
        return _fail(problem)
    _update_lock(pr=number)
    print(json.dumps({"ok": True, "pr": number, "files": len(paths),
                      "resumed": action == "resume", "held": hold}))
    return 0


def merge() -> int:
    if dry_run_active() or str(_current_branch()).startswith(DRY_RUN_BRANCH_PREFIX):
        sha = _discard_dry_run_branch()
        print(json.dumps({"ok": True, "dry_run": True, "merged": None,
                          "sha": sha, "skipped": "dry-run does not merge"}))
        return 0
    lock = _read_lock() or {}
    name, pr = run_branch(lock), lock.get("pr")
    if not name or not pr:
        return _fail("no PR recorded for this run — run land first")
    rc, head = _run(["gh", "pr", "view", str(pr), "--json", "headRefName",
                     "-q", ".headRefName"])
    if rc or head != name:
        return _fail(f"PR #{pr} is not this run's branch ({head!r} != {name!r})")
    problem = _merge_pr(pr)
    if problem:
        return _fail(problem)
    problem = _return_to_main(name)
    if problem:
        return _fail(f"merged, but {problem}")
    print(json.dumps({"ok": True, "merged": pr, "note": sync_home()}))
    return 0


def notify_args(message: str) -> list[str] | None:
    """osascript argv for one macOS notification. The text travels as an
    argument, never inside the script, so it cannot inject AppleScript."""
    line = " ".join(str(message).split())[:230]
    if not line:
        return None
    return ["osascript",
            "-e", "on run argv",
            "-e", 'display notification (item 1 of argv) with title "AI stocks" '
                  'sound name "Submarine"',
            "-e", "end run", "--", line]


def notify(message: str) -> int:
    if dry_run_active():
        print(json.dumps({"ok": True, "dry_run": True, "notified": None,
                          "skipped": "dry-run does not notify"}))
        return 0
    args = notify_args(message)
    if not args:
        return _fail("empty notification")
    rc, out = _run(args, timeout=20)
    if rc:
        return _fail(f"notification not shown: {out[:160]}")
    print(json.dumps({"ok": True, "notified": args[-1]}, ensure_ascii=False))
    return 0


def release(job: str) -> int:
    """Drop the lock if it is this job's. A run that never got the lock used
    to delete whichever one was there."""
    owner = (_read_lock() or {}).get("job")
    if owner and owner != job:
        return _fail(f"the lock belongs to {owner}, not {job} — left alone")
    sha = None
    if dry_run_active():
        caller = ROOT
        try:
            if RUN_FOLDER.exists():
                globals()["ROOT"] = RUN_FOLDER
                sha = _discard_dry_run_branch()
        finally:
            globals()["ROOT"] = caller
    LOCK_PATH.unlink(missing_ok=True)
    if sha:
        print(f"dry-run commit {sha}")
    print("lock released")
    return 0


def main(argv=None) -> int:
    def add_shadow_flags(parser, *, default_dry, default_ref):
        parser.add_argument("--dry-run", action="store_true", default=default_dry,
                            help="shadow run: skip live PR sweep/merge, push, PR "
                                 "creation, auto-merge, and Notion writes")
        parser.add_argument("--base-ref", default=default_ref,
                            help="with --dry-run, pin the checkout to this ref or SHA")

    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    add_shadow_flags(ap, default_dry=False, default_ref=None)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("preflight")
    add_shadow_flags(p, default_dry=argparse.SUPPRESS, default_ref=argparse.SUPPRESS)
    p.add_argument("--job", required=True)
    s = sub.add_parser("scan-filings")
    add_shadow_flags(s, default_dry=argparse.SUPPRESS, default_ref=argparse.SUPPRESS)
    s.add_argument("--scope", choices=["watch", "all"], default="watch")
    s.add_argument("--days", type=int, default=3)
    s.add_argument("--out")
    br = sub.add_parser("branch")
    add_shadow_flags(br, default_dry=argparse.SUPPRESS, default_ref=argparse.SUPPRESS)
    lg = sub.add_parser("log")
    add_shadow_flags(lg, default_dry=argparse.SUPPRESS, default_ref=argparse.SUPPRESS)
    lg.add_argument("--text", required=True)
    ln = sub.add_parser("land")
    add_shadow_flags(ln, default_dry=argparse.SUPPRESS, default_ref=argparse.SUPPRESS)
    ln.add_argument("--message", required=True)
    ln.add_argument("--body-file")
    ln.add_argument("--hold", action="store_true",
                    help="tests failed: open the PR as a draft and do not merge; "
                         "the next run lists it as unfinished")
    mg = sub.add_parser("merge")
    add_shadow_flags(mg, default_dry=argparse.SUPPRESS, default_ref=argparse.SUPPRESS)
    nt = sub.add_parser("notify")
    add_shadow_flags(nt, default_dry=argparse.SUPPRESS, default_ref=argparse.SUPPRESS)
    nt.add_argument("--message", required=True)
    rl = sub.add_parser("release")
    add_shadow_flags(rl, default_dry=argparse.SUPPRESS, default_ref=argparse.SUPPRESS)
    rl.add_argument("--job", required=True)
    rs = sub.add_parser("resolved")
    add_shadow_flags(rs, default_dry=argparse.SUPPRESS, default_ref=argparse.SUPPRESS)
    rs.add_argument("--branch", required=True)
    a = ap.parse_args(argv)
    problem = configure_run(dry_run=a.dry_run, base_ref=a.base_ref)
    if problem:
        return _fail(problem)
    if a.cmd == "preflight":
        return preflight(a.job)
    if a.cmd == "scan-filings":
        return scan_filings(a.scope, a.days, a.out)
    if a.cmd == "branch":
        return branch()
    if a.cmd == "log":
        return log(a.text)
    if a.cmd == "land":
        return land(a.message, a.body_file, a.hold)
    if a.cmd == "merge":
        return merge()
    if a.cmd == "notify":
        return notify(a.message)
    if a.cmd == "resolved":
        return resolved(a.branch)
    return release(a.job)


if __name__ == "__main__":
    sys.exit(main())

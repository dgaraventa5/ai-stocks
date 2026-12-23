"""Phase-3 scheduled executor — §C5 of the agentic-execution spec (2026-08-09).

Dom-activated (launchctl), never activated by Claude. Safety posture under
scheduling (per C5: with the human gone, kill switch + caps are the only
control left):
  - notification on EVERY execution attempt outcome
  - auto-halt on ANY validation failure (not just investigate-later flags)
  - full-turnover tickets are NEVER auto-executed (no --allow-full-turnover
    here, deliberately — a full redeploy is a sit-up-and-look event)
  - expired / already-receipted tickets are skipped silently
  - after a successful send, reconcile immediately via the transport's READ
    methods and notify on any anomaly

Config: launchd/com.dom.aistocks.executor.plist (weekdays 06:35 PT).
Activation + rollback: docs/superpowers/specs/2026-08-09-phase3-activation.md.
"""
from __future__ import annotations

import datetime as dt
import json
import subprocess
import sys
from pathlib import Path

from run_home import home_of

_REPO_ROOT = Path(__file__).resolve().parent.parent
LIVE_DIR = home_of(_REPO_ROOT) / 'tracking' / 'live'


def _parse_iso(ts: str) -> dt.datetime:
    return dt.datetime.fromisoformat(ts.replace('Z', '+00:00'))


def pick_ticket(live_dir: Path, now: str) -> Path | None:
    """Newest ticket that is neither expired nor already executed."""
    live_dir = Path(live_dir)
    candidates = []
    for p in sorted((live_dir / 'tickets').glob('ticket-*.json')):
        tk = json.loads(p.read_text())
        receipt = live_dir / 'receipts' / f"receipt-{tk['ticket_id']}.json"
        if receipt.exists():
            continue
        if _parse_iso(now) > _parse_iso(tk['expires_at']):
            continue
        candidates.append((p.stat().st_mtime, p))
    return max(candidates)[1] if candidates else None


def macos_notify(msg: str) -> None:
    print(msg)
    try:
        subprocess.run(
            ['osascript', '-e',
             f'display notification {json.dumps(msg)} '
             f'with title "AI-stocks executor" sound name "Submarine"'],
            timeout=10, capture_output=True)
    except Exception:
        pass   # notification is best-effort; the log line above always lands


def _is_stale_quote(failure: str) -> bool:
    from execute_ticket import STALE_QUOTE_MARK   # lazy (minimal-CI convention)
    return STALE_QUOTE_MARK in failure


def cron_run(live_dir: Path, runner, notifier, now: str, regen=None,
             last_event_date: str | None = None) -> int:
    """One scheduled pass. runner(ticket_path) -> execute_ticket.run result.
    regen(basis_event) -> fresh ticket path (or None) for the quote-drift
    retry; basis_event is the refused ticket's own event (None if absent).
    last_event_date is the newest model event's date (rule 37 retry check)."""
    live_dir = Path(live_dir)
    ticket = pick_ticket(live_dir, now)
    if ticket is None:
        return 0                                  # quiet no-op (normal case)
    notify_skipped_buys(ticket, notifier)

    def attempt(path):
        try:
            return runner(path)
        except (SystemExit, Exception) as e:      # token/network — nothing sent
            notifier(f'executor cron: transport error, nothing sent — {e} '
                     f'(check token: ROBINHOOD_MCP_TOKEN / Claude Code OAuth)')
            return None

    res = attempt(ticket)
    if res is None:
        return 1
    # 2026-09-08 (Dom-approved): a refusal on quote drift ALONE means the
    # evening ticket's reference prices went stale overnight, not that
    # anything is wrong with the account. Regenerate once with live quotes
    # (fresh limits, same actual holdings) and try that ticket; any other
    # failure, or a still-stale regeneration, halts as before.
    if (res['failures'] and regen is not None
            and all(_is_stale_quote(f) for f in res['failures'])):
        # Rule 37: the retry rebuilds from the live Targets, so if the model
        # moved after this ticket, leave it to the newer event's own ticket.
        basis_date = (json.loads(ticket.read_text()).get('basis_event')
                      or {}).get('date', '')
        if last_event_date and last_event_date > basis_date:
            notifier(f'executor cron: ticket {ticket.name} refused on quote '
                     f'drift and the model changed since — nothing sent')
            return 0
        notifier(f'executor cron: ticket {ticket.name} refused on quote '
                 f'drift only — regenerating with live quotes')
        try:
            # Regenerate under the REFUSED ticket's own basis event, so the
            # retry keeps its identity (a monthly rebalance must not come
            # back labelled as the last model event, whose ticket id may
            # already carry a receipt).
            basis = json.loads(ticket.read_text()).get('basis_event')
            fresh = regen(basis)
        except Exception as e:
            fresh = None
            notifier(f'executor cron: regeneration failed — {e}')
        if fresh is None:
            res = {**res, 'failures': res['failures']
                   + ['regeneration unavailable — see log']}
        else:
            ticket = Path(fresh)
            res = attempt(ticket)
            if res is None:
                return 1
    if res['failures']:
        # C5: any validation failure under scheduling raises the kill switch.
        halt = live_dir / 'trading-halt.flag'
        halt.write_text(
            f'{now} auto-halt (scheduled executor, C5): ticket {ticket.name} '
            f'refused:\n' + '\n'.join(f'- {f}' for f in res['failures']) + '\n')
        notifier(f'executor cron: HALT raised — ticket {ticket.name} refused '
                 f'({len(res["failures"])} gate failures). Clear '
                 f'trading-halt.flag deliberately after investigating.')
        return 1
    if res['sent']:
        notifier(f'executor cron: ticket {ticket.name} executed — receipt '
                 f'written. Reconciling.')
    return 0


def wait_for_network(host: str = 'agent.robinhood.com', attempts: int = 5,
                     delay: float = 3.0, resolver=None, sleeper=None) -> bool:
    """True once `host` resolves, retrying between attempts.

    launchd fires this job during DarkWake (a display-off maintenance wake).
    On battery, Power Nap restricts network access for user processes, so DNS
    fails instantly (Errno 8) and the machine returns to sleep ~2s later —
    2026-08-12..14, where every scheduled recon AND every benchmark fetch
    failed while attended runs worked fine. Retrying rides out a wake race;
    a genuinely restricted DarkWake still fails, but now says so plainly.
    """
    if resolver is None:
        import socket
        resolver = socket.gethostbyname
    if sleeper is None:
        import time
        sleeper = time.sleep
    for i in range(attempts):
        try:
            resolver(host)
            return True
        except OSError:
            if i < attempts - 1:
                sleeper(delay)
    return False


def _reconcile_via_transport(transport, notifier) -> bool:
    """Recon using READ methods only (D). Failure here is flagged, never
    fatal — any orders are already safely receipted. Returns True only when
    a snapshot was written from live reads in THIS call."""
    if not wait_for_network():
        notifier('recon skipped: network unavailable (likely a DarkWake '
                 'maintenance wake on battery — see plist caffeinate note) — '
                 'run reconcile_account.py in an attended session')
        return False
    try:
        import reconcile_account as ra
        positions = transport.positions()
        prices = transport.quotes(sorted(positions)) if positions else {}
        pf = transport.portfolio()
        state = {
            'as_of': dt.date.today().isoformat(),
            'cash': pf['cash'], 'equity': pf['equity'],
            'positions': {t: {'shares': sh, 'price': prices.get(t, 0.0)}
                          for t, sh in positions.items()},
            'orders': transport.orders(),
        }
        res = ra.run(state, live_dir=LIVE_DIR,
                     target_weights=ra._targets_from_workbook())
        if res['halted'] or res['anomalies']:
            notifier(f'recon after execution: HALTED — '
                     f'{"; ".join(res["anomalies"]) or "pre-existing halt"}')
        return True
    except Exception as e:
        notifier(f'recon after execution FAILED ({e}) — run '
                 f'reconcile_account.py in an attended session')
        return False


# ---------------------------------------------------------------- heartbeat

def heartbeat_stamp(live_dir: Path, job: str, today: str | None = None) -> None:
    """Record that `job` completed today. Local-only (inside the privacy
    boundary): autonomy needs a liveness record, not a committed artifact."""
    p = Path(live_dir) / 'heartbeat.json'
    try:
        hb = json.loads(p.read_text())
    except (OSError, ValueError):
        hb = {}
    hb[job] = today or dt.date.today().isoformat()
    p.write_text(json.dumps(hb, indent=2) + '\n')


# The performance series moved to GitHub Actions on 2026-09-22
# (series_freshness.py watches it there).
WATCHED_JOBS = ['recon', 'execute', 'ticket_gen']


def stale_jobs(live_dir: Path, jobs: list[str], today: str | None = None,
               max_age_days: int = 3) -> list[str]:
    """Jobs that never ran or haven't run within max_age_days — the weekly
    scan surfaces these so silent failures become visible flags."""
    p = Path(live_dir) / 'heartbeat.json'
    try:
        hb = json.loads(p.read_text())
    except (OSError, ValueError):
        hb = {}
    ref = dt.date.fromisoformat(today or dt.date.today().isoformat())
    out = []
    for job in jobs:
        last = hb.get(job)
        if last is None or (ref - dt.date.fromisoformat(last)).days > max_age_days:
            out.append(job)
    return out


# ------------------------------------------------------------- daily runner

def ticket_covers_event(ticket: dict, live_dir: Path, now: str) -> bool:
    """Does this ticket still stand as the answer to its model event?

    Only if it is still ACTIONABLE: either it was executed (a receipt exists,
    whatever the outcome of the individual legs) or it has not yet expired.

    Added 2026-09-08 (spec §3c). Before this, the mere existence of a ticket
    file counted as coverage forever. The 2026-09-04 VRT top-up was generated
    on a Friday, never had an execution slot before its TTL (the launchd
    executor only executes at 06:35 PT on weekdays, and Monday was Labor Day),
    and lapsed unexecuted — after which that dead file was still treated as
    the event's answer and nothing regenerated. PR #57 fixed the TTL that
    caused that particular lapse; this fixes what happens when one lapses
    anyway.
    """
    receipt = (Path(live_dir) / 'receipts'
               / f"receipt-{ticket.get('ticket_id')}.json")
    if receipt.exists():
        return True                       # actioned; expiry after that is moot
    return ticket.get('expires_at', '') > now


def ticket_gen_if_stale(live_dir: Path, last_event: dict, gen,
                        now: str | None = None) -> bool:
    """Generate a ticket when the newest model event isn't covered by any
    still-actionable ticket (closes the cloud-fired-event gap: cloud sessions
    log events but can't see tracking/live/, so ticket generation happens
    here, on the machine that has the snapshots).

    Self-limiting: a regenerated ticket is unexpired and therefore covers the
    event until IT lapses, so this produces at most one ticket per TTL window
    rather than one per run.
    """
    live_dir = Path(live_dir)
    now = now or dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    newest = ''
    for p in (live_dir / 'tickets').glob('ticket-*.json'):
        ticket = json.loads(p.read_text())
        if not ticket_covers_event(ticket, live_dir, now):
            continue                      # lapsed + never executed → not an answer
        basis = ticket.get('basis_event', {})
        newest = max(newest, basis.get('date', ''))
    if last_event.get('date', '') > newest:
        gen(last_event)
        return True
    return False


def notify_skipped_buys(ticket_path: Path, notifier) -> None:
    """Rule 37: say which buys the data check left off a ticket, and why."""
    for t, why in json.loads(Path(ticket_path).read_text()).get(
            'skipped_buys', {}).items():
        notifier(f"pipeline: {t} buy left off the ticket: {'; '.join(why)}")


# ------------------------------------------------- monthly rebalance (2026-10-05)

REBALANCE_JOB = 'rebalance_monthly'


def monthly_rebalance_due(live_dir: Path, today: str) -> bool:
    """True on the first TRADING-day run of a calendar month that has not yet
    produced a rebalance ticket. The heartbeat's `rebalance_monthly` date is
    the memory: a Mac that was off on the 1st catches up on its next trading
    day, and a month is never rebalanced twice."""
    import trading_calendar as tc
    if not tc.is_trading_day(dt.date.fromisoformat(today)):
        return False
    try:
        hb = json.loads((Path(live_dir) / 'heartbeat.json').read_text())
    except (OSError, ValueError):
        hb = {}
    return hb.get(REBALANCE_JOB, '')[:7] < today[:7]


def monthly_rebalance(live_dir: Path, recon, gen, notifier,
                      today: str) -> bool:
    """Monthly full rebalance to the model's target weights (Dom 2026-10-05).

    recon() must write today's snapshot from LIVE account reads and return
    True; gen(event) builds the ticket from that snapshot. Anything else →
    no ticket and no stamp (rule 29: share deltas come from actuals, never
    assumed), so the next trading day retries. The file merely EXISTING is
    not enough: an earlier same-day snapshot (an attended recon, a prior
    run) would otherwise size orders from stale holdings when this run's
    reads failed. The ticket then goes through the ordinary
    execute step and every C2 gate; nothing here sends an order."""
    live_dir = Path(live_dir)
    if not monthly_rebalance_due(live_dir, today):
        return False
    fresh = recon() is True
    if not (fresh and (live_dir / 'recon'
                       / f'snapshot-{today}.json').exists()):
        notifier('monthly rebalance SKIPPED: no fresh account snapshot '
                 '(login expired or network down) — will retry next trading '
                 'day')
        return False
    path = gen({'date': today, 'kind': REBALANCE_JOB,
                'reason': 'scheduled monthly rebalance to target weights'})
    if path is None:
        notifier('monthly rebalance: ticket generation refused — see log')
        return False
    heartbeat_stamp(live_dir, REBALANCE_JOB, today=today)
    notifier(f'monthly rebalance: generated {Path(path).name}')
    return True


LOGIN_HELP = ('Robinhood login expired or missing. In a terminal in this '
              'project run `python3 scripts/robinhood_auth.py login` and '
              'approve in the browser; the next scheduled run picks it up.')


def preflight_login(make_transport, notifier):
    """Build the transport and prove the login works with one READ call
    before any step runs. Returns the transport, or None after a loud,
    specific notification — 2026-09-15..22 every run died on a 401 buried
    in the log while nothing told Dom to log in again."""
    try:
        transport = make_transport()
        transport.portfolio()
        return transport
    except (SystemExit, Exception) as e:
        msg = str(e)
        if '401' in msg or 'Unauthorized' in msg or 'No Robinhood MCP token' in msg:
            notifier(f'pipeline: {LOGIN_HELP}')
        else:
            notifier(f'pipeline: cannot reach Robinhood ({msg}) — nothing run')
        return None


def daily_run(live_dir: Path, steps: list[tuple], notifier,
              today: str | None = None) -> int:
    """Run named steps in order; a failure notifies and moves on (isolated),
    a success stamps the heartbeat. Exit 1 if anything failed."""
    rc = 0
    for name, fn in steps:
        try:
            fn()
            heartbeat_stamp(live_dir, name, today=today)
        except (SystemExit, Exception) as e:
            notifier(f'pipeline step {name} FAILED: {e}')
            rc = 1
    return rc


def _series_step(run=None, notifier=None) -> None:
    """Retired local writer retained as an explicit fail-closed compatibility hook.

    GitHub Actions owns the deterministic performance-series artifact. Keeping
    this named step as a no-op prevents old attended close-mode invocations
    from becoming a second writer.
    """
    del run
    notifier = notifier or print
    notifier('performance series skipped: GitHub Daily site refresh is the sole owner')


def main(mode: str = 'auto') -> int:
    from execute_ticket import RobinhoodTransport, _load_roster, run as exec_run
    now = dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    if mode == 'auto':   # launchd schedules 06:35 open; time split supports manual runs
        mode = 'open' if dt.datetime.now().hour < 12 else 'close'
    if not wait_for_network():
        macos_notify('pipeline: network unavailable — nothing run')
        return 1
    transport = preflight_login(RobinhoodTransport, macos_notify)
    if transport is None:
        return 1
    today = dt.date.today().isoformat()

    def last_event():
        from portfolio_model import load_cfg
        last_ev = load_cfg()['events'][-1]
        return {'date': last_ev['date'],
                'kind': last_ev.get('kind', 'membership'),
                'reason': last_ev.get('reason', '')}

    def regenerate(basis=None):
        from generate_trade_ticket import (generate, on_model_event,
                                           _targets_weights)
        event = basis or last_event()
        # A buy the data check left off must not come back on the retry.
        if event.get('kind') == REBALANCE_JOB:
            return generate(_targets_weights()[0], event)
        return on_model_event(event, _targets_weights()[0])

    def execute_step():
        def runner(ticket_path):
            return exec_run(ticket_path, live_dir=LIVE_DIR,
                            roster=_load_roster(), transport=transport,
                            confirm=True, now=now)
        if cron_run(LIVE_DIR, runner, macos_notify, now, regen=regenerate,
                    last_event_date=last_event()['date']) != 0:
            raise RuntimeError('execution refused or transport error (see log)')

    def ticket_step():
        from generate_trade_ticket import (on_model_event, _targets_weights,
                                           auto_tickets_on)
        if not auto_tickets_on():
            print('ticket_gen: automatic tickets are OFF — skipped')
            return
        ticket_gen_if_stale(
            LIVE_DIR, last_event(),
            gen=lambda ev: on_model_event(ev, _targets_weights()[0]))

    def recon_step():
        _reconcile_via_transport(transport, macos_notify)

    def rebalance_step():
        from generate_trade_ticket import (generate, _targets_weights,
                                           auto_tickets_on)
        if not auto_tickets_on():
            # no stamp: the month stays un-rebalanced, so it is caught up
            # on the first trading-day run after tickets are turned back on
            print('rebalance: automatic tickets are OFF — skipped')
            return
        monthly_rebalance(
            LIVE_DIR,
            recon=lambda: _reconcile_via_transport(transport, macos_notify),
            gen=lambda ev: generate(_targets_weights()[0], ev),
            notifier=macos_notify, today=today)

    if mode == 'open':
        steps = [('rebalance', rebalance_step), ('ticket_gen', ticket_step),
                 ('execute', execute_step), ('recon', recon_step)]
    else:
        steps = [('series', _series_step), ('recon', recon_step)]
    return daily_run(LIVE_DIR, steps, macos_notify)


def executor_host(platform: str | None = None) -> bool:
    """The Robinhood executor and gitignored heartbeat.json live on the Mac.
    Linux research hosts must not treat a missing heartbeat as a dead pipeline."""
    return (platform or sys.platform) == 'darwin'


def heartbeat_check(live_dir: Path | None = None, platform: str | None = None,
                    today: str | None = None) -> int:
    """Weekly-scan heartbeat. Exact Mac behaviour; skipped on other hosts."""
    if not executor_host(platform):
        print('heartbeat check skipped: executor runs on the Mac, not this host')
        return 0
    stale = stale_jobs(live_dir or LIVE_DIR, WATCHED_JOBS, today=today)
    if stale:
        print(f'STALE pipeline jobs (no successful run in >3d): '
              f'{", ".join(stale)}')
        return 1
    print('all pipeline heartbeats fresh ✓')
    return 0


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser(description='Daily local pipeline runner (§C5)')
    ap.add_argument('--mode', choices=['auto', 'open', 'close'], default='auto')
    ap.add_argument('--heartbeat-check', action='store_true',
                    help='print stale pipeline jobs and exit (weekly-scan step)')
    args = ap.parse_args()
    if args.heartbeat_check:
        sys.exit(heartbeat_check())
    sys.exit(main(args.mode))

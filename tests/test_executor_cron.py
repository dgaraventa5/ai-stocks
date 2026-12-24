"""Phase-3 scheduled executor wrapper (§C5 of the agentic-execution spec).

Safety posture under scheduling: auto-halt on ANY validation failure (the
kill switch + caps are the only human control left), notification on every
execution, full-turnover tickets NEVER auto-executed, expired/receipted
tickets skipped silently.
"""
import json

import pytest

import executor_cron as ec

NOW = '2026-08-13T14:00:00Z'


def write_ticket(tdir, ticket_id, expires, orders=1):
    p = tdir / f'ticket-{ticket_id}.json'
    p.write_text(json.dumps({
        'ticket_id': ticket_id, 'expires_at': expires,
        'orders': [{'ticker': 'NVDA', 'side': 'buy', 'shares': 1.0,
                    'limit_price': 100.0, 'tif': 'day',
                    'notional_est': 100.0}] * orders}))
    return p


@pytest.fixture
def live_dir(tmp_path):
    d = tmp_path / 'live'
    (d / 'tickets').mkdir(parents=True)
    (d / 'receipts').mkdir()
    return d


# ---- ticket selection ----

def test_picks_newest_unexecuted_unexpired(live_dir):
    write_ticket(live_dir / 'tickets', '2026-08-11-tier', '2026-08-13T20:00:00Z')
    newest = write_ticket(live_dir / 'tickets', '2026-08-12-membership',
                          '2026-08-14T20:00:00Z')
    assert ec.pick_ticket(live_dir, now=NOW) == newest


def test_skips_expired_and_receipted(live_dir):
    write_ticket(live_dir / 'tickets', '2026-08-10-tier', '2026-08-12T20:00:00Z')
    done = write_ticket(live_dir / 'tickets', '2026-08-12-membership',
                        '2026-08-14T20:00:00Z')
    (live_dir / 'receipts' / 'receipt-2026-08-12-membership.json').write_text('{}')
    assert ec.pick_ticket(live_dir, now=NOW) is None
    assert done.exists()   # untouched, just skipped


def test_no_tickets_is_quiet_noop(live_dir):
    notes = []
    rc = ec.cron_run(live_dir, runner=None, notifier=notes.append, now=NOW)
    assert rc == 0 and notes == []


# ---- execution outcomes ----

def test_success_notifies(live_dir):
    write_ticket(live_dir / 'tickets', '2026-08-12-membership',
                 '2026-08-14T20:00:00Z')
    notes = []
    rc = ec.cron_run(live_dir,
                     runner=lambda p: {'failures': [], 'sent': True,
                                       'receipt': 'r'},
                     notifier=notes.append, now=NOW)
    assert rc == 0
    assert any('executed' in n for n in notes)
    assert not (live_dir / 'trading-halt.flag').exists()


def test_any_validation_failure_auto_halts_and_notifies(live_dir):
    write_ticket(live_dir / 'tickets', '2026-08-12-membership',
                 '2026-08-14T20:00:00Z')
    notes = []
    rc = ec.cron_run(live_dir,
                     runner=lambda p: {'failures': ['NVDA: not in roster'],
                                       'sent': False, 'receipt': None},
                     notifier=notes.append, now=NOW)
    assert rc == 1
    halt = (live_dir / 'trading-halt.flag').read_text()
    assert 'scheduled' in halt and 'not in roster' in halt
    assert any('HALT' in n for n in notes)


def test_transport_error_notifies_without_halt(live_dir):
    # Token expiry / network down: nothing was at risk, so no halt — but Dom
    # must hear about it (the pipeline is silently dead otherwise).
    write_ticket(live_dir / 'tickets', '2026-08-12-membership',
                 '2026-08-14T20:00:00Z')

    def boom(p):
        raise SystemExit('No Robinhood MCP token found')
    notes = []
    rc = ec.cron_run(live_dir, runner=boom, notifier=notes.append, now=NOW)
    assert rc == 1
    assert not (live_dir / 'trading-halt.flag').exists()
    assert any('token' in n.lower() for n in notes)


# ---- heartbeat (autonomy improvement #3) ----

def test_heartbeat_stamp_merges_jobs(live_dir):
    ec.heartbeat_stamp(live_dir, 'series', today='2026-08-13')
    ec.heartbeat_stamp(live_dir, 'recon', today='2026-08-14')
    hb = json.loads((live_dir / 'heartbeat.json').read_text())
    assert hb == {'series': '2026-08-13', 'recon': '2026-08-14'}


def test_stale_jobs_flags_old_and_missing(live_dir):
    ec.heartbeat_stamp(live_dir, 'series', today='2026-08-01')
    ec.heartbeat_stamp(live_dir, 'recon', today='2026-08-13')
    stale = ec.stale_jobs(live_dir, ['series', 'recon', 'execute'],
                          today='2026-08-14', max_age_days=3)
    assert 'series' in stale          # 13 days old
    assert 'execute' in stale         # never ran
    assert 'recon' not in stale


# ---- daily runner orchestration (autonomy improvement #1) ----

def test_daily_run_stamps_success_and_isolates_failure(live_dir):
    ran, notes = [], []

    def ok(name):
        return lambda: ran.append(name)

    def boom():
        raise RuntimeError('yahoo hiccup')
    rc = ec.daily_run(live_dir,
                      steps=[('series', boom), ('recon', ok('recon')),
                             ('execute', ok('execute'))],
                      notifier=notes.append, today='2026-08-13')
    assert rc == 1
    assert ran == ['recon', 'execute']            # failure didn't block later steps
    assert any('series' in n and 'yahoo' in n for n in notes)
    hb = json.loads((live_dir / 'heartbeat.json').read_text())
    assert set(hb) == {'recon', 'execute'}        # only successes stamped


def test_ticket_gen_when_model_event_newer_than_newest_ticket(live_dir):
    write_ticket(live_dir / 'tickets', '2026-08-10-tier', '2026-08-12T20:00:00Z')
    (live_dir / 'tickets' / 'ticket-2026-08-10-tier.json').write_text(json.dumps(
        {'ticket_id': '2026-08-10-tier', 'expires_at': '2026-08-12T20:00:00Z',
         'basis_event': {'date': '2026-08-10', 'kind': 'tier'}, 'orders': []}))
    gen_calls = []
    ec.ticket_gen_if_stale(
        live_dir,
        last_event={'date': '2026-08-12', 'kind': 'membership',
                    'reason': 'TSM enters'},
        gen=lambda ev: gen_calls.append(ev))
    assert gen_calls and gen_calls[0]['date'] == '2026-08-12'


def test_ticket_gen_skips_when_ticket_already_covers_event(live_dir):
    (live_dir / 'tickets' / 'ticket-2026-08-12-membership.json').write_text(
        json.dumps({'ticket_id': '2026-08-12-membership',
                    'expires_at': '2026-08-14T20:00:00Z',
                    'basis_event': {'date': '2026-08-12', 'kind': 'membership'},
                    'orders': []}))
    gen_calls = []
    ec.ticket_gen_if_stale(
        live_dir, last_event={'date': '2026-08-12', 'kind': 'membership'},
        gen=lambda ev: gen_calls.append(ev), now=NOW)
    assert gen_calls == []      # unexpired + unexecuted → still actionable


def test_uncovered_model_event_generates_a_ticket(live_dir):
    # Rule 37 (2026-11-01): a held ticket does not cover its event, so the
    # event still gets a live ticket, built through the data check.
    (live_dir / 'tickets' / 'held-ticket-2026-08-12-membership.json').write_text(
        json.dumps({'ticket_id': '2026-08-12-membership',
                    'expires_at': '2026-08-14T20:00:00Z',
                    'basis_event': {'date': '2026-08-12', 'kind': 'membership'},
                    'orders': []}))
    made = []
    assert ec.ticket_gen_if_stale(
        live_dir, {'date': '2026-08-12', 'kind': 'membership'},
        gen=made.append, now=NOW) is True
    assert len(made) == 1


def test_skipped_buys_are_notified_with_their_reasons(tmp_path):
    p = tmp_path / 'ticket.json'
    p.write_text(json.dumps({'skipped_buys': {'RDDT': ['fell 29% in 5 sessions']}}))
    notes = []
    ec.notify_skipped_buys(p, notes.append)
    assert notes == ['pipeline: RDDT buy left off the ticket: fell 29% in 5 sessions']


def test_full_turnover_ticket_never_auto_executed(live_dir):
    """The wrapper runs the executor WITHOUT --allow-full-turnover; a
    full-redeploy refusal therefore halts + notifies rather than sneaking a
    high-turnover trade through on a schedule."""
    write_ticket(live_dir / 'tickets', '2026-08-12-membership',
                 '2026-08-14T20:00:00Z')
    notes = []
    rc = ec.cron_run(live_dir,
                     runner=lambda p: {'failures': ['turnover 81% > cap 50%'],
                                       'sent': False, 'receipt': None},
                     notifier=notes.append, now=NOW)
    assert rc == 1
    assert 'turnover' in (live_dir / 'trading-halt.flag').read_text()


# ---- DarkWake network race (2026-08-12..14: every scheduled recon failed) ----

def test_wait_for_network_true_without_sleeping_when_resolvable():
    slept = []
    ok = ec.wait_for_network(resolver=lambda h: '1.2.3.4',
                             sleeper=slept.append)
    assert ok is True
    assert slept == []


def test_wait_for_network_retries_then_succeeds():
    """launchd fires the job during DarkWake; Wi-Fi reassociates a beat later."""
    calls, slept = [], []
    def resolver(host):
        calls.append(host)
        if len(calls) < 3:
            raise OSError(8, 'nodename nor servname provided, or not known')
        return '1.2.3.4'
    assert ec.wait_for_network(resolver=resolver, sleeper=slept.append) is True
    assert len(calls) == 3
    assert len(slept) == 2          # slept only between attempts


def test_wait_for_network_gives_up_and_does_not_sleep_after_last_attempt():
    slept = []
    def resolver(host):
        raise OSError(8, 'nodename nor servname provided, or not known')
    ok = ec.wait_for_network(attempts=3, resolver=resolver,
                             sleeper=slept.append)
    assert ok is False
    assert len(slept) == 2          # n-1 sleeps for n attempts


def test_recon_skipped_with_clear_message_when_network_down(live_dir,
                                                            monkeypatch):
    """The old failure surfaced as a cryptic urlopen error. Name the cause."""
    monkeypatch.setattr(ec, 'wait_for_network', lambda **kw: False)
    notes = []
    class Boom:
        def positions(self): raise AssertionError('must not touch the network')
    ec._reconcile_via_transport(Boom(), notes.append)
    assert len(notes) == 1
    assert 'network unavailable' in notes[0].lower()
    assert 'darkwake' in notes[0].lower()


# ---- series ownership is GitHub-only (2026-09-22) ---------------------------


def test_series_step_is_retired_and_never_invokes_a_writer():
    notes = []

    def forbidden_run(*args, **kwargs):
        raise AssertionError('local runner must not write the performance series')

    ec._series_step(run=forbidden_run, notifier=notes.append)

    assert notes == [
        'performance series skipped: GitHub Daily site refresh is the sole owner'
    ]


# ---- 3c (2026-09-08): an expired, unexecuted ticket does not cover ----------
# ticket_gen_if_stale treated an event as covered if ANY ticket file existed
# for it — executed or not, expired or not. The 2026-09-04 VRT top-up was
# generated Friday, never had an execution slot before its TTL, and lapsed;
# the mere existence of that file then meant the event stayed "covered" and
# nothing regenerated. The VRT underweight survived a month on that alone.

def _covering_ticket(live_dir, ticket_id, date, expires):
    (live_dir / 'tickets' / f'ticket-{ticket_id}.json').write_text(json.dumps(
        {'ticket_id': ticket_id, 'expires_at': expires,
         'basis_event': {'date': date, 'kind': 'resize_monthly'},
         'orders': []}))


def test_expired_unexecuted_ticket_does_not_cover_event(live_dir):
    _covering_ticket(live_dir, '2026-08-12-resize_monthly', '2026-08-12',
                     '2026-08-12T20:00:00Z')          # already lapsed at NOW
    gen_calls = []
    ec.ticket_gen_if_stale(
        live_dir, last_event={'date': '2026-08-12', 'kind': 'resize_monthly'},
        gen=lambda ev: gen_calls.append(ev), now=NOW)
    assert gen_calls, 'a lapsed, never-executed ticket must be regenerated'


def test_expired_but_executed_ticket_still_covers_event(live_dir):
    """A receipt means it WAS actioned — expiry afterwards is irrelevant."""
    _covering_ticket(live_dir, '2026-08-12-resize_monthly', '2026-08-12',
                     '2026-08-12T20:00:00Z')
    (live_dir / 'receipts' / 'receipt-2026-08-12-resize_monthly.json').write_text(
        json.dumps({'ticket_id': '2026-08-12-resize_monthly',
                    'orders': [{'ticker': 'VRT', 'state': 'queued'}]}))
    gen_calls = []
    ec.ticket_gen_if_stale(
        live_dir, last_event={'date': '2026-08-12', 'kind': 'resize_monthly'},
        gen=lambda ev: gen_calls.append(ev), now=NOW)
    assert gen_calls == []


def test_regeneration_is_self_limiting(live_dir):
    """Regenerating must not spam a ticket per run: the fresh ticket is
    unexpired, so it covers until IT lapses (one per TTL window at most)."""
    _covering_ticket(live_dir, '2026-08-12-resize_monthly', '2026-08-12',
                     '2026-08-12T20:00:00Z')
    calls = []

    def gen(ev):
        calls.append(ev)
        _covering_ticket(live_dir, '2026-08-12-resize_monthly-2', ev['date'],
                         '2026-08-15T20:00:00Z')      # fresh TTL, unexpired

    for _ in range(3):
        ec.ticket_gen_if_stale(
            live_dir,
            last_event={'date': '2026-08-12', 'kind': 'resize_monthly'},
            gen=gen, now=NOW)
    assert len(calls) == 1


# ---- 2026-09-08: regenerate on quote drift instead of halting -------------

STALE = ('TSM: limit 425.43 is 3.2% from live quote 439.57 — stale ticket in '
         'a moving market, regenerate')


def _drift_then_ok(live_dir, second_failures=None):
    """runner refuses the ORIGINAL ticket on quote drift; the regenerated
    ticket gets `second_failures` (default: clean execution)."""
    old = write_ticket(live_dir / 'tickets', '2026-08-12-membership',
                       '2026-08-14T20:00:00Z')
    new = live_dir / 'tickets' / 'ticket-2026-08-12-membership-2.json'
    seen = []

    def runner(p):
        seen.append(p)
        if p == old:
            return {'failures': [STALE], 'sent': False, 'receipt': None}
        return {'failures': second_failures or [], 'sent': not second_failures,
                'receipt': 'r' if not second_failures else None}

    def regen(basis=None):
        new.write_text(old.read_text())
        return new
    return old, new, seen, runner, regen


def test_quote_drift_retry_refused_when_model_moved_since_ticket(live_dir):
    # Rule 37: a retry rebuilds from the live Targets, so a model change after
    # the release would trade unapproved. Nothing is sent and nothing halts.
    (live_dir / 'tickets' / 'ticket-2026-08-12-membership.json').write_text(
        json.dumps({'ticket_id': '2026-08-12-membership',
                    'expires_at': '2026-08-14T20:00:00Z',
                    'basis_event': {'date': '2026-08-12', 'kind': 'membership'},
                    'orders': []}))
    regen_calls, notes = [], []

    def runner(p):
        return {'failures': [STALE], 'sent': False, 'receipt': None}

    rc = ec.cron_run(live_dir, runner=runner, notifier=notes.append, now=NOW,
                     regen=lambda b=None: regen_calls.append(b),
                     last_event_date='2026-08-13')
    assert rc == 0
    assert regen_calls == []
    assert not (live_dir / 'trading-halt.flag').exists()
    assert any('model changed since' in n for n in notes)


def test_quote_drift_retry_runs_when_model_unchanged(live_dir):
    old = write_ticket(live_dir / 'tickets', '2026-08-12-membership',
                       '2026-08-14T20:00:00Z')
    tk = json.loads(old.read_text())
    tk['basis_event'] = {'date': '2026-08-12', 'kind': 'membership'}
    old.write_text(json.dumps(tk))
    new = live_dir / 'tickets' / 'ticket-2026-08-12-membership-2.json'

    def regen(basis=None):
        new.write_text(old.read_text())
        return new

    seen = []

    def runner(p):
        seen.append(p)
        return ({'failures': [STALE], 'sent': False, 'receipt': None}
                if p == old else {'failures': [], 'sent': True, 'receipt': 'r'})

    rc = ec.cron_run(live_dir, runner=runner, notifier=lambda m: None, now=NOW,
                     regen=regen, last_event_date='2026-08-12')
    assert rc == 0
    assert seen == [old, new]


def test_quote_drift_refusal_regenerates_and_executes_fresh_ticket(live_dir):
    old, new, seen, runner, regen = _drift_then_ok(live_dir)
    notes = []
    rc = ec.cron_run(live_dir, runner=runner, notifier=notes.append, now=NOW,
                     regen=regen)
    assert rc == 0
    assert seen == [old, new]
    assert not (live_dir / 'trading-halt.flag').exists()
    assert any('regenerat' in n for n in notes)
    assert any('executed' in n for n in notes)


def test_regenerated_ticket_still_stale_halts(live_dir):
    old, new, seen, runner, regen = _drift_then_ok(live_dir,
                                                   second_failures=[STALE])
    notes = []
    rc = ec.cron_run(live_dir, runner=runner, notifier=notes.append, now=NOW,
                     regen=regen)
    assert rc == 1 and seen == [old, new]          # exactly one retry
    halt = (live_dir / 'trading-halt.flag').read_text()
    assert new.name in halt and 'stale' in halt


def test_non_drift_failure_halts_without_regen(live_dir):
    write_ticket(live_dir / 'tickets', '2026-08-12-membership',
                 '2026-08-14T20:00:00Z')
    regen_calls = []
    rc = ec.cron_run(
        live_dir,
        runner=lambda p: {'failures': [STALE, 'NVDA: not in roster'],
                          'sent': False, 'receipt': None},
        notifier=lambda m: None, now=NOW,
        regen=lambda basis=None: regen_calls.append(1))
    assert rc == 1 and regen_calls == []
    assert (live_dir / 'trading-halt.flag').exists()


def test_regen_unavailable_halts(live_dir):
    """No recon snapshot -> generate() returns None -> halt, not a loop."""
    write_ticket(live_dir / 'tickets', '2026-08-12-membership',
                 '2026-08-14T20:00:00Z')
    notes = []
    rc = ec.cron_run(live_dir,
                     runner=lambda p: {'failures': [STALE], 'sent': False,
                                       'receipt': None},
                     notifier=notes.append, now=NOW, regen=lambda basis=None: None)
    assert rc == 1 and (live_dir / 'trading-halt.flag').exists()


# ---- monthly rebalance + login preflight (2026-10-05) ----

def _stamp(live_dir, **jobs):
    (live_dir / 'heartbeat.json').write_text(json.dumps(jobs))


def test_monthly_rebalance_due_on_first_trading_run_of_month(live_dir):
    _stamp(live_dir, rebalance_monthly='2026-09-01')
    assert ec.monthly_rebalance_due(live_dir, '2026-10-01')      # Thursday
    assert not ec.monthly_rebalance_due(live_dir, '2026-09-30')  # same month


def test_monthly_rebalance_never_due_on_a_closed_day(live_dir):
    assert not ec.monthly_rebalance_due(live_dir, '2026-10-03')  # Saturday
    assert not ec.monthly_rebalance_due(live_dir, '2026-12-25')  # Christmas


def test_monthly_rebalance_catches_up_after_a_missed_first_day(live_dir):
    _stamp(live_dir, rebalance_monthly='2026-09-01')
    assert ec.monthly_rebalance_due(live_dir, '2026-10-06')


def test_monthly_rebalance_generates_once_and_stamps(live_dir):
    (live_dir / 'recon').mkdir()
    events, notes = [], []

    def recon():
        (live_dir / 'recon' / 'snapshot-2026-10-01.json').write_text('{}')
        return True

    def gen(ev):
        events.append(ev)
        return live_dir / 'tickets' / 'ticket-2026-10-01-rebalance_monthly.json'

    assert ec.monthly_rebalance(live_dir, recon, gen, notes.append, '2026-10-01')
    assert events[0]['kind'] == 'rebalance_monthly'
    assert not ec.monthly_rebalance(live_dir, recon, gen, notes.append, '2026-10-02')
    assert len(events) == 1


def test_monthly_rebalance_without_fresh_snapshot_makes_no_ticket(live_dir):
    (live_dir / 'recon').mkdir()
    events, notes = [], []
    done = ec.monthly_rebalance(live_dir, lambda: False, events.append,
                                notes.append, '2026-10-01')
    assert not done and not events
    assert 'SKIPPED' in notes[0]
    assert ec.monthly_rebalance_due(live_dir, '2026-10-02')      # retries


class _T:
    def __init__(self, err=None):
        self.err = err

    def portfolio(self):
        if self.err:
            raise self.err
        return {'cash': 1.0, 'equity': 2.0}


def test_preflight_login_returns_transport_when_read_works():
    notes = []
    t = _T()
    assert ec.preflight_login(lambda: t, notes.append) is t
    assert not notes


def test_preflight_login_tells_dom_to_log_in_on_401():
    notes = []
    t = _T(RuntimeError('HTTP Error 401: Unauthorized'))
    assert ec.preflight_login(lambda: t, notes.append) is None
    assert 'robinhood_auth.py login' in notes[0]


def test_preflight_login_handles_missing_token():
    notes = []

    def make():
        raise SystemExit('No Robinhood MCP token found.')

    assert ec.preflight_login(make, notes.append) is None
    assert 'robinhood_auth.py login' in notes[0]


def test_monthly_rebalance_ignores_a_stale_same_day_snapshot(live_dir):
    # An earlier same-day snapshot exists, but THIS run's live reads failed.
    (live_dir / 'recon').mkdir()
    (live_dir / 'recon' / 'snapshot-2026-10-01.json').write_text('{}')
    events, notes = [], []
    done = ec.monthly_rebalance(live_dir, lambda: False, events.append,
                                notes.append, '2026-10-01')
    assert not done and not events
    assert ec.monthly_rebalance_due(live_dir, '2026-10-02')


def test_quote_drift_retry_keeps_the_refused_tickets_identity(live_dir):
    old = write_ticket(live_dir / 'tickets', '2026-10-01-rebalance_monthly',
                       '2026-10-05T20:00:00Z')
    tk = json.loads(old.read_text())
    tk['basis_event'] = {'date': '2026-10-01', 'kind': 'rebalance_monthly'}
    old.write_text(json.dumps(tk))
    got = []

    def runner(path):
        return {'failures': [STALE], 'sent': False, 'receipt': None}

    def regen(basis=None):
        got.append(basis)
        return None

    ec.cron_run(live_dir, runner, lambda m: None, '2026-10-01T14:00:00Z',
                regen=regen)
    assert got == [{'date': '2026-10-01', 'kind': 'rebalance_monthly'}]


def test_heartbeat_check_only_watches_jobs_that_still_run():
    # 'series' left the daily run on 2026-09-22 and alarmed every week after
    assert ec.WATCHED_JOBS == ['recon', 'execute', 'ticket_gen']


def test_heartbeat_check_on_mac_still_flags_missing_and_stale(live_dir, capsys):
    assert ec.heartbeat_check(live_dir, platform='darwin', today='2026-08-14') == 1
    assert 'STALE pipeline jobs' in capsys.readouterr().out
    for job in ec.WATCHED_JOBS:
        ec.heartbeat_stamp(live_dir, job, today='2026-08-14')
    assert ec.heartbeat_check(live_dir, platform='darwin', today='2026-08-14') == 0
    assert 'fresh' in capsys.readouterr().out


def test_heartbeat_check_on_a_linux_research_host_does_not_false_alarm(
        live_dir, capsys):
    # heartbeat.json is gitignored and stays on the Mac; a missing file on
    # Linux used to look like every pipeline job was dead.
    assert not (live_dir / 'heartbeat.json').exists()
    assert ec.heartbeat_check(live_dir, platform='linux', today='2026-08-14') == 0
    out = capsys.readouterr().out
    assert 'skipped' in out and 'STALE' not in out

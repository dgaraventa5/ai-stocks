"""Generate an executable trade ticket from a model event — spec §B (2026-08-09).

Holdings come from the latest reconciliation snapshot (ACTUAL account state,
never the previous model event — partial fills and drift must not compound,
B2). Reference prices come from the existing yfinance price path. The output
is an append-only JSON ticket under tracking/live/tickets/ (gitignored, §E)
that ONLY scripts/execute_ticket.py — run by Dom — can turn into orders.

Called automatically by refresh_targets on every real model event (B1), or
manually:
  python3 scripts/generate_trade_ticket.py            # from current Targets
"""
from __future__ import annotations

import datetime as dt
import json
import sys
from pathlib import Path

from run_home import home_of
import trade_ticket as tt

_REPO_ROOT = Path(__file__).resolve().parent.parent
LIVE_DIR = home_of(_REPO_ROOT) / 'tracking' / 'live'


PCONFIG = _REPO_ROOT / 'tracking' / 'portfolio-config.json'


def auto_tickets_on(path=PCONFIG) -> bool:
    """`execution.auto_tickets` in tracking/portfolio-config.json (Dom
    2026-11-20: off while data issues are sorted out). When off, no ticket is
    written for a model event or the monthly rebalance; a manual ticket
    (`python3 scripts/generate_trade_ticket.py`) still works. Missing key →
    on (prior behavior); unreadable config → off (fail closed)."""
    try:
        cfg = json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return False
    return bool((cfg.get('execution') or {}).get('auto_tickets', True))


def _flag(msg: str) -> None:
    print(f'FLAG: {msg}', file=sys.stderr)


def _latest_snapshot(live_dir: Path) -> dict | None:
    snaps = sorted((Path(live_dir) / 'recon').glob('snapshot-*.json'))
    return json.loads(snaps[-1].read_text()) if snaps else None


def _exit_pending() -> set[str]:
    """Names with a running rule-26 exit clock (performance-config
    `exit_pending`). Lazy import: portfolio_model pulls yfinance."""
    try:
        from portfolio_model import load_cfg
        return set((load_cfg().get('exit_pending') or {}).keys())
    except Exception as e:                       # flagged, never fatal
        _flag(f'exit_pending unavailable ({e}) — no buy exclusions applied')
        return set()


def _skipped_buys(buy_check, orders: list[dict]) -> dict:
    """Run the data check. If it breaks, no buy has been checked, so none go."""
    if buy_check is None:
        return {}
    try:
        return buy_check(orders)
    except Exception as e:
        return {o['ticker']: [f'data check failed ({e})']
                for o in orders if o['side'] == 'buy'}


def generate(target_weights: dict[str, float], event: dict, *,
             live_dir: Path = LIVE_DIR, prices_fn=None,
             now: str | None = None, no_buy=None,
             buy_check=None) -> Path | None:
    """Build + write the ticket. Returns the path, or None (flagged) when no
    reconciliation snapshot exists — deltas from assumed holdings are exactly
    the compounding error B2 forbids, so we refuse rather than guess."""
    live_dir = Path(live_dir)
    snap = _latest_snapshot(live_dir)
    if snap is None:
        _flag('no recon snapshot under tracking/live/recon/ — ticket NOT '
              'generated. Run reconcile_account.py first (need actual '
              'holdings, not assumptions — spec B2).')
        return None

    cfg = dict(tt.DEFAULTS)
    cfg_path = live_dir / 'executor-config.json'
    if cfg_path.exists():
        cfg.update(json.loads(cfg_path.read_text()))
    if tt.LEGACY_TTL_KEY in cfg:
        _flag(f'{tt.LEGACY_TTL_KEY} in executor-config.json is IGNORED — '
              f'ticket TTL is TICKET_TTL_TRADING_DAYS '
              f'({cfg["TICKET_TTL_TRADING_DAYS"]}) since 2026-09-08; remove '
              f'the stale key (deliberate edit, C3)')

    tickers = sorted(set(target_weights) | set(snap['positions']))
    if prices_fn is None:
        # Default: one batched RH-first / yfinance-fallback fetch.
        import price_source
        prices = price_source.ref_prices(tickers)
    else:
        prices = {}
        for t in tickers:
            px = prices_fn(t)
            if px:
                prices[t] = px
    # Dom 2026-09-09: never ADD to a name whose exit clock is running.
    no_buy = _exit_pending() if no_buy is None else set(no_buy)
    result = tt.compute_orders(target_weights, snap['positions'],
                               snap['cash'], prices, cfg, no_buy=no_buy)
    skipped_buys = _skipped_buys(buy_check, result['orders'])
    if skipped_buys:
        result = tt.compute_orders(target_weights, snap['positions'],
                                   snap['cash'], prices, cfg,
                                   no_buy=no_buy | set(skipped_buys))
    for u in result['untradeable']:
        _flag(f"{u['ticker']}: {u['reason']}")
    for s in result['skipped']:
        _flag(f"{s['ticker']}: {s['reason']}")

    now = now or dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    ticket = tt.build_ticket(result, basis_event=event, created_at=now,
                             cfg=cfg, account_state_as_of=snap['as_of'])
    if skipped_buys:
        ticket['skipped_buys'] = skipped_buys
        for t, why in skipped_buys.items():
            _flag(f"{t}: buy left off the ticket: {'; '.join(why)}")

    tdir = live_dir / 'tickets'
    tdir.mkdir(parents=True, exist_ok=True)
    # Append-only: a regenerated ticket is a NEW file (B3) AND a new id. The
    # executor's executed-once gate keys on receipt-{ticket_id}, so reusing
    # the id of a ticket that already has a receipt (even a failed run) made
    # every same-day regeneration unexecutable (2026-11-16). The checksum
    # covers the orders only, so suffixing the id is safe.
    base_id = ticket['ticket_id']
    rdir = live_dir / 'receipts'
    n = 1

    def _id_taken(tid: str) -> bool:
        return (any(tdir.glob(f'*ticket-{tid}.json'))
                or (rdir / f'receipt-{tid}.json').exists())

    while _id_taken(ticket['ticket_id']):
        n += 1
        ticket['ticket_id'] = f'{base_id}-{n}'
    path = tdir / f"ticket-{ticket['ticket_id']}.json"
    path.write_text(json.dumps(ticket, indent=2) + '\n')
    f = ticket.get('funding') or {}
    print(f'ticket written: {path} ({len(ticket["orders"])} orders, '
          f'{len(ticket["suppressed"])} dust-suppressed, '
          f'{len(ticket["untradeable"])} untradeable, '
          f'{len(ticket["skipped"])} skipped; funding scale '
          f'{f.get("scale", 1.0):.3f})')
    retire_superseded(tdir, live_dir / 'receipts', keep=path, now=now)
    return path


def retire_superseded(tdir: Path, rdir: Path, *, keep: Path, now: str) -> list:
    """Rename every OTHER still-actionable ticket (un-receipted, unexpired)
    to superseded-<name> so it leaves the executor's ticket-*.json glob.

    A new ticket is computed from actual holdings and the current targets,
    so it subsumes any older unexecuted plan; leaving both live lets the
    scheduled executor run the newest today and the stale one tomorrow
    (added 2026-09-08 — the NTAP entry ticket would have re-executed the
    morning after the equal-weight migration filled). Receipted and expired
    tickets are untouched: their history is closed either way."""
    now_dt = dt.datetime.fromisoformat(now.replace('Z', '+00:00'))
    retired = []
    for p in sorted(Path(tdir).glob('ticket-*.json')):
        if p == keep:
            continue
        try:
            tk = json.loads(p.read_text())
        except ValueError:
            continue
        if (Path(rdir) / f"receipt-{tk.get('ticket_id')}.json").exists():
            continue
        exp = tk.get('expires_at')
        if exp and dt.datetime.fromisoformat(exp.replace('Z', '+00:00')) < now_dt:
            continue
        target = p.with_name(f'superseded-{p.name}')
        n = 2
        while target.exists():      # never overwrite an earlier superseded
            target = p.with_name(   # ticket (B3 append-only; hit 2026-10-05)
                f'superseded-{p.stem}.{n}{p.suffix}')
            n += 1
        p.rename(target)
        retired.append(target)
        _flag(f'{p.name} superseded by {keep.name} — renamed to {target.name}')
    return retired


def on_model_event(event: dict, weights: dict[str, float],
                   auto_tickets: bool | None = None, **kwargs) -> Path | None:
    """B1 hook target: refresh_targets calls this on every real fired event.
    Rule 37: the ticket trades at the next 06:35 run, minus any buy the data
    check flags. Writes nothing while automatic tickets are off."""
    if auto_tickets is None:
        auto_tickets = auto_tickets_on()
    if not auto_tickets:
        _flag(f"automatic tickets are OFF (portfolio-config execution."
              f"auto_tickets) — no ticket for the {event.get('date')} "
              f"{event.get('kind', 'membership')} event. For a trade, generate "
              f"a manual ticket in an attended session.")
        return None
    import ticket_data_check
    return generate(weights, event, buy_check=ticket_data_check.check_buys,
                    **kwargs)


def _targets_weights() -> tuple[dict[str, float], dict]:
    from openpyxl import load_workbook   # lazy
    wb = load_workbook(_REPO_ROOT / '00-master' / 'portfolio.xlsx')
    ws = wb['Targets']
    hdr = [c.value for c in ws[2]]
    col = {name: i for i, name in enumerate(hdr)}
    out = {}
    for row in ws.iter_rows(min_row=3, values_only=True):
        if row[0] and row[0] != 'TOTAL' and row[col['Include?']] == 'Y':
            out[row[0]] = (row[col['Target %']] or 0) / 100.0
    title = str(ws.cell(row=1, column=1).value or '')
    return out, title


if __name__ == '__main__':
    # Takes no arguments. Parse anyway so `--help` (or a typo) prints usage
    # instead of silently writing a live ticket — which is what happened on
    # 2026-10-11 when the script was asked for its help text.
    import argparse
    argparse.ArgumentParser(
        description='Write a manual trade ticket from the committed Targets '
                    'and the latest recon snapshot. Takes no arguments.'
    ).parse_args()
    weights, title = _targets_weights()
    event = {'date': dt.date.today().isoformat(), 'kind': 'manual',
             'reason': f'manual generation from committed Targets ({title})'}
    p = generate(weights, event)
    sys.exit(0 if p else 1)

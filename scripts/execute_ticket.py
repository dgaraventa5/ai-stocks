"""Deterministic ticket executor — §C of the agentic-execution spec (2026-08-09).

Dom-run, no LLM anywhere. Reads a ticket, validates (C2 gates — ANY failure
refuses the WHOLE ticket), transmits marketable-limit orders over the
Robinhood MCP HTTP endpoint, writes a receipt. Default is dry-run: print the
order table and every validation result, send nothing. `--confirm` sends.

This file is the ONLY order writer in the repo (CLAUDE.md rule 29): the MCP
order tool name appears nowhere else, and Claude never calls it. Caps live in
tracking/live/executor-config.json (C3) — a deliberate edit, not a CLI flag.

Usage:
  python3 scripts/execute_ticket.py --ticket tracking/live/tickets/T.json
  python3 scripts/execute_ticket.py --ticket ... --confirm
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import subprocess
import sys
from pathlib import Path

from run_home import home_of

_REPO_ROOT = Path(__file__).resolve().parent.parent
LIVE_DIR = home_of(_REPO_ROOT) / 'tracking' / 'live'
MCP_URL = 'https://agent.robinhood.com/mcp/trading'
QUOTE_TOL = 0.03          # C2.5: refuse limits >3% from the live quote
STALE_QUOTE_MARK = 'stale ticket in a moving market'   # C2.5 failure tag
# C2.3 (amended 2026-09-08, Dom-approved): same-ticket sell proceeds fund buys,
# credited at (1 - haircut) — a resize in a fully invested account has ~no idle
# cash, and until this every ticket that ever filled was buys-from-cash. The
# haircut constant is OWNED by trade_ticket.DEFAULTS (cfg-overridable) so the
# builder's self-funding scale and this gate can never disagree. The
# execution loop places sells first and WAITS for the proceeds to show up as
# cash before sending buys (broker rejects buys placed ahead of settlement:
# VRT 2026-08-17 "You can only purchase 0 shares").
FUNDING_WAIT_S = 90       # max wait for sell proceeds before buys are skipped
# Buys are sent as DOLLAR orders scaled pro-rata to the cash actually in the
# account once sells have landed (2026-10-11, Dom: "i want as little cash in
# the account as possible"). The broker spends exactly the dollars named, so
# buys cannot outspend funding — which is what the old 2% sizing buffer and
# the unspent slice of the sell-proceeds haircut were protecting, at the cost
# of ~2-4% of the account sitting idle after every ticket.
CASH_RESERVE_PCT = 0.0025  # slice of live cash left unspent (fees/rounding)
CASH_RESERVE_MIN = 0.25    # ...and never less than this many dollars
SWEEP_MAX_SCALE = 1.10     # buys may grow at most 10% over the ticket to
                           # absorb idle cash; more than that is not a sweep
BROKER_MIN_DOLLARS = 1.00  # broker rejects dollar orders under $1
FUNDING_POLL_S = 5
REQUIRED_CAPS = ('ACCOUNT_CAP', 'MAX_ORDER_NOTIONAL', 'MAX_TURNOVER_PCT')


# ---------------------------------------------------------------- validation

def _parse_iso(ts: str) -> dt.datetime:
    return dt.datetime.fromisoformat(ts.replace('Z', '+00:00'))


def _in_regular_hours(now_iso: str) -> bool:
    """9:30–16:00 ET, Mon–Fri (holidays not modeled — the broker's own
    rejection covers those)."""
    from zoneinfo import ZoneInfo
    t = _parse_iso(now_iso).astimezone(ZoneInfo('America/New_York'))
    return t.weekday() < 5 and (9, 30) <= (t.hour, t.minute) and t.hour < 16


def validate(ticket: dict, *, cfg: dict | None, roster: set[str],
             cash: float, equity: float, quotes: dict[str, float],
             receipt_path: Path, halt_path: Path, now: str,
             allow_full_turnover: bool = False,
             held: dict[str, float] | None = None) -> list[str]:
    """C2 gates. Returns ALL failures (empty list = ticket may transmit)."""
    fails: list[str] = []
    orders = ticket.get('orders', [])

    # C3: caps must exist before anything else is trusted.
    if cfg is None:
        return ['executor-config.json missing — caps are required (C3); '
                'create tracking/live/executor-config.json']
    for key in REQUIRED_CAPS:
        if key not in cfg:
            fails.append(f'{key} missing from executor-config.json (C3)')
    if fails:
        return fails

    # C2.1 — integrity / expiry / executed-once
    import trade_ticket as tt
    if tt.ticket_checksum(orders) != ticket.get('checksum'):
        fails.append('checksum mismatch — ticket was modified after generation')
    if _parse_iso(now) > _parse_iso(ticket['expires_at']):
        fails.append(f'ticket expired at {ticket["expires_at"]} '
                     f'(stale market context — regenerate)')
    if receipt_path.exists():
        # Executed-once guard — but a receipt where EVERY order died at
        # transmit (schema rejection, transport down) means nothing reached
        # the broker, so the re-run is legitimate (2026-08-11: all 10 orders
        # bounced on MCP param typing and the receipt then blocked the fix).
        # Any order without a transmit_error state may exist broker-side:
        # refuse — double-execution risk beats convenience.
        try:
            prior_orders = json.loads(receipt_path.read_text()).get('orders')
        except ValueError:
            prior_orders = None
        all_failed = bool(prior_orders) and all(
            o.get('state') == 'transmit_error' for o in prior_orders)
        if all_failed:
            print(f're-run allowed: prior receipt {receipt_path.name} shows '
                  f'all orders transmit_error (nothing was placed)')
        else:   # placed, partial, empty, or unreadable: fail closed
            fails.append(f'already executed — receipt exists: '
                         f'{receipt_path.name}')

    # Fractional orders transmit as market-type (no fractional limit orders
    # on Robinhood) and are accepted only in regular hours — refuse rather
    # than let the broker bounce them one by one.
    if (any(o['shares'] % 1 != 0 for o in orders)
            and not _in_regular_hours(now)):
        fails.append('fractional orders are market-type and accepted only '
                     'during regular market hours (9:30–16:00 ET Mon–Fri) — '
                     're-run while the market is open')

    # C2.4 — kill switch
    if halt_path.exists():
        why = halt_path.read_text().strip()
        print(f'TRADING HALT ACTIVE: {why}')
        fails.append(f'kill switch present ({halt_path.name}) — clear it '
                     f'deliberately after investigating')

    # C2.2 — roster allowlist. A name the model just exited is off the roster
    # by definition, so a sell passes when the account really holds that many
    # shares (2026-10-30: this gate refused the AMZN exit from 10-19 on). Buys
    # stay roster-only.
    for o in orders:
        if o['ticker'] in roster:
            continue
        have = (held or {}).get(o['ticker'], 0.0)
        if o['side'] == 'sell' and have > 0:
            if o['shares'] > have + 1e-6:
                fails.append(f"{o['ticker']}: sell of {o['shares']} exceeds "
                             f'shares held ({have})')
            continue
        fails.append(f"{o['ticker']}: not in current Targets roster — "
                     f'executor cannot be pointed at arbitrary symbols')

    # dollar_amount is executor-internal: allocate_buys() sets it from live
    # cash at send time. A ticket that arrives carrying one would have its
    # size chosen outside the gates below (which read notional_est), so
    # refuse it rather than trust or silently strip it.
    for o in orders:
        if 'dollar_amount' in o:
            fails.append(f"{o['ticker']}: ticket order carries dollar_amount — "
                         f'that field is set by the executor, never by a ticket')

    # C2.3 — notional / cash / turnover / account cap
    max_order = float(cfg['MAX_ORDER_NOTIONAL'])
    for o in orders:
        if o['notional_est'] > max_order + 1e-6:
            fails.append(f"{o['ticker']}: notional {o['notional_est']:.2f} > "
                         f'MAX_ORDER_NOTIONAL {max_order:.2f}')
    buys = sum(o['notional_est'] for o in orders if o['side'] == 'buy')
    sells = sum(o['notional_est'] for o in orders if o['side'] == 'sell')
    haircut = float(cfg.get('SELL_PROCEEDS_HAIRCUT',
                            tt.DEFAULTS['SELL_PROCEEDS_HAIRCUT']))
    proceeds = sells * (1 - haircut)
    if buys > cash + proceeds + 1e-6:
        fails.append(f'total buy notional {buys:.2f} > available cash '
                     f'{cash:.2f} + sell proceeds {proceeds:.2f} '
                     f'(sells {sells:.2f} less {haircut:.0%} haircut)')
    if buys > 0 and equity > float(cfg['ACCOUNT_CAP']) + 1e-6:
        fails.append(f'account equity {equity:.2f} > ACCOUNT_CAP '
                     f"{float(cfg['ACCOUNT_CAP']):.2f} — refusing buys "
                     f'(this system may not manage more than the cap)')
    turnover = sum(o['notional_est'] for o in orders)
    max_turn = float(cfg['MAX_TURNOVER_PCT'])
    if equity > 0 and turnover / equity > max_turn and not allow_full_turnover:
        fails.append(f'turnover {turnover / equity:.0%} > cap {max_turn:.0%} '
                     f'— a full redeploy needs --allow-full-turnover')

    # C2.5 — live-price sanity
    for o in orders:
        q = quotes.get(o['ticker'])
        if q is None or q <= 0:
            fails.append(f"{o['ticker']}: no live quote — cannot sanity-check "
                         f'limit price')
        elif abs(o['limit_price'] - q) / q > QUOTE_TOL:
            fails.append(f"{o['ticker']}: limit {o['limit_price']} is "
                         f'{abs(o["limit_price"] - q) / q:.1%} from live quote '
                         f'{q} — {STALE_QUOTE_MARK}, regenerate')
    return fails


# ---------------------------------------------------------------- execution

def run(ticket_path, *, live_dir: Path, roster: set[str], transport,
        confirm: bool = False, allow_full_turnover: bool = False,
        now: str | None = None, sleeper=None) -> dict:
    import time
    sleeper = sleeper or time.sleep
    live_dir = Path(live_dir)
    ticket = json.loads(Path(ticket_path).read_text())
    now = now or dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')

    cfg_path = live_dir / 'executor-config.json'
    cfg = json.loads(cfg_path.read_text()) if cfg_path.exists() else None
    receipt_path = (live_dir / 'receipts'
                    / f"receipt-{ticket['ticket_id']}.json")
    halt_path = live_dir / 'trading-halt.flag'

    pf = transport.portfolio()
    quotes = transport.quotes([o['ticker'] for o in ticket.get('orders', [])])
    held = (transport.positions()
            if any(o['side'] == 'sell' and o['ticker'] not in roster
                   for o in ticket.get('orders', [])) else {})

    print(f"ticket {ticket['ticket_id']}  "
          f"({len(ticket.get('orders', []))} orders, "
          f"equity at gen {ticket.get('account_equity_at_gen')})")
    for o in ticket.get('orders', []):
        print(f"  {o['side']:<5} {o['ticker']:<7} {o['shares']:>10.4f} sh "
              f"@ limit {o['limit_price']:>9.2f}  (~{o['notional_est']:.2f})")

    fails = validate(ticket, cfg=cfg, roster=roster, cash=pf['cash'],
                     equity=pf['equity'], quotes=quotes,
                     receipt_path=receipt_path, halt_path=halt_path, now=now,
                     allow_full_turnover=allow_full_turnover, held=held)
    for f in fails:
        print(f'  REFUSE: {f}')
    if fails:
        print('ticket REFUSED — nothing sent')
        return {'failures': fails, 'sent': False, 'receipt': None}
    print('all validation gates passed')
    if not confirm:
        print('dry run (no --confirm) — nothing sent')
        return {'failures': [], 'sent': False, 'receipt': None}

    results = []

    def place(o):
        o = {**o, 'ref_id': order_ref_id(ticket['ticket_id'], o)}
        try:
            r = transport.place_equity_order(o)
            results.append({**o, 'order_id': r.get('order_id'),
                            'state': r.get('state', 'submitted'),
                            **({'raw_response': r['raw_response']}
                               if 'raw_response' in r else {})})
        except Exception as e:   # record, never silently drop (rule 3)
            results.append({**o, 'order_id': None, 'state': 'transmit_error',
                            'error': str(e)})
            print(f"  TRANSMIT ERROR {o['ticker']}: {e}")

    sells = [o for o in ticket['orders'] if o['side'] == 'sell']
    buys = [o for o in ticket['orders'] if o['side'] != 'sell']
    sweep = None
    for o in sells:
        place(o)
    if buys:
        needed = sum(o['notional_est'] for o in buys)
        funded = _wait_for_funding(transport, needed, sleeper)
        if funded:
            live_cash = float(transport.portfolio().get('cash') or 0.0)
            sized, sweep = allocate_buys(buys, live_cash,
                                         float(cfg['MAX_ORDER_NOTIONAL']))
            print(f"  buys sized to live cash {live_cash:.2f}: ticket "
                  f"{sweep['requested']:.2f} -> sending {sweep['sent']:.2f} "
                  f"(scale {sweep['scale']:.4f})")
            for o in sized:
                if o.get('dollar_amount') is None:
                    results.append({**o,
                                    'ref_id': order_ref_id(ticket['ticket_id'], o),
                                    'order_id': None, 'state': 'not_sent',
                                    'error': f'under the broker minimum of '
                                             f'${BROKER_MIN_DOLLARS:.2f} after '
                                             f'sizing to live cash'})
                    continue
                place(o)
        else:
            msg = (f'funding: sell proceeds did not reach cash within '
                   f'{FUNDING_WAIT_S}s (need {needed:.2f}) — buys NOT sent; '
                   f'regenerate a ticket for them')
            print(f'  {msg}')
            for o in buys:
                results.append({**o, 'ref_id': order_ref_id(ticket['ticket_id'], o),
                                'order_id': None, 'state': 'not_sent',
                                'error': msg})
    receipt = {'ticket_id': ticket['ticket_id'], 'sent_at': now,
               'checksum': ticket['checksum'], 'orders': results}
    if sweep is not None:
        receipt['sweep'] = sweep
    receipt_path.parent.mkdir(parents=True, exist_ok=True)
    if receipt_path.exists():   # all-transmit_error re-run: archive, don't erase
        stamp = now.replace(':', '').replace('-', '')[:15]
        receipt_path.rename(receipt_path.with_name(
            f'{receipt_path.stem}.superseded-{stamp}.json'))
    receipt_path.write_text(json.dumps(receipt, indent=2) + '\n')
    print(f'receipt written: {receipt_path}')

    # A leg that died at transmit never reached the broker, so this run did NOT
    # do what the ticket asked — report it as a failure even though other legs
    # went through. Until 2026-09-08 this returned failures=[] and the run
    # exited 0: on 2026-08-17 VRT's leg was rejected ("You can only purchase 0
    # shares") while 14 legs transmitted, the run reported success, and the
    # position sat 67% underweight for three weeks. The receipt recorded it
    # correctly the whole time; only the report to the caller was wrong.
    #
    # `sent` stays True and the receipt is unchanged BY DESIGN. Orders did
    # reach the broker, and the executed-once guard must keep refusing a re-run
    # of this ticket — double-execution is far worse than an underweight. This
    # changes what is REPORTED, never what is RE-SENT; remediation is a NEW
    # ticket from the next drift pass (spec §3c).
    failures = [f"transmit failed {o['ticker']}: {o.get('error', 'unknown')}"
                for o in results if o.get('state') == 'transmit_error']
    failures += [f"{o['ticker']}: {o.get('error', 'not sent')}"
                 for o in results if o.get('state') == 'not_sent']
    if failures:
        print(f'{len(failures)} of {len(results)} orders FAILED to transmit '
              f'(the rest were sent); this run is a failure — regenerate a '
              f'ticket for the missing legs, do NOT re-run this one')
    return {'failures': failures, 'sent': True, 'receipt': receipt_path}


def allocate_buys(buys: list[dict], live_cash: float,
                  max_order: float) -> tuple[list[dict], dict]:
    """Size each buy in DOLLARS, pro-rata to the cash actually available.

    Returns (orders, sweep). Each order gains `dollar_amount` (None when the
    slice falls under the broker minimum and must not be sent). The total
    never exceeds live cash less a small reserve, so no buy can fail for lack
    of funds; it grows at most SWEEP_MAX_SCALE over the ticket, and no single
    order exceeds MAX_ORDER_NOTIONAL — both so that unexpected cash (a deposit)
    is never deployed by a ticket that did not plan for it. Cents round DOWN.
    """
    requested = sum(o['notional_est'] for o in buys)
    reserve = max(CASH_RESERVE_MIN, live_cash * CASH_RESERVE_PCT)
    budget = max(live_cash - reserve, 0.0)
    scale = min(budget / requested, SWEEP_MAX_SCALE) if requested > 0 else 0.0
    out = []
    for o in buys:
        dollars = int(min(o['notional_est'] * scale, max_order) * 100) / 100
        out.append({**o, 'dollar_amount':
                    dollars if dollars >= BROKER_MIN_DOLLARS else None})
    sent = sum(o['dollar_amount'] or 0.0 for o in out)
    sweep = {'live_cash': round(live_cash, 2), 'reserve': round(reserve, 2),
             'requested': round(requested, 2), 'sent': round(sent, 2),
             'scale': round(scale, 6),
             'left_idle': round(live_cash - sent, 2)}
    return out, sweep


def _wait_for_funding(transport, needed: float, sleeper) -> bool:
    """Poll the account's cash until it covers `needed` (sell proceeds
    landing), up to FUNDING_WAIT_S. Checks before the first sleep, so a
    buys-only ticket against idle cash never waits."""
    waited = 0.0
    while True:
        cash = float(transport.portfolio().get('cash') or 0.0)
        if cash + 1e-6 >= needed:
            return True
        if waited >= FUNDING_WAIT_S:
            return False
        print(f'  waiting for sell proceeds: cash {cash:.2f} < {needed:.2f} '
              f'({waited:.0f}s)')
        sleeper(FUNDING_POLL_S)
        waited += FUNDING_POLL_S


def extract_order_ack(payload) -> dict:
    """Find the order acknowledgement in a place_equity_order response.

    The 2026-08-12 execution proved the ack is nested deeper than a top-level
    d['id'] (all 10 receipts recorded order_id=None while the orders filled).
    Walk the payload for the first dict that looks order-shaped — has a state
    plus an id/order_id — wherever the server nests it. Returns {} when
    nothing matches; the caller then preserves the raw response instead."""
    def walk(node):
        if isinstance(node, dict):
            if 'state' in node and ('id' in node or 'order_id' in node):
                return node
            for v in node.values():
                hit = walk(v)
                if hit is not None:
                    return hit
        elif isinstance(node, list):
            for v in node:
                hit = walk(v)
                if hit is not None:
                    return hit
        return None
    return walk(payload) or {}


def order_ref_id(ticket_id: str, order: dict) -> str:
    """Deterministic idempotency key: same ticket + same logical order ->
    same UUID, so a retry after a transport failure can never double-place
    (the upstream deduplicates by ref_id)."""
    import uuid
    return str(uuid.uuid5(uuid.NAMESPACE_URL,
                          f'ai-stocks:{ticket_id}:{order["ticker"]}:'
                          f'{order["side"]}:{order["shares"]:.4f}'))


def format_quantity(shares: float) -> str:
    """Share count as the broker's string, never rounded UP. Positions
    carry 6 decimals since dollar-amount buys (2026-10-11); formatting a
    full-position exit to 4dp rounded the holding UP (e.g. 0.123457 ->
    "0.1235") and the broker refused it as "Not enough shares to sell" (2026-11-16, three
    times). Truncate at 6dp; keep the 4dp form when it is exact."""
    micro = int(shares * 1_000_000 + 1e-6)    # floor at 6dp, float-safe
    if micro % 100 == 0:
        return f'{micro / 1_000_000:.4f}'
    return f'{micro / 1_000_000:.6f}'


def mcp_order_params(account_number: str, order: dict) -> dict:
    """Robinhood MCP place_equity_order arguments. Schema constraints
    (discovered 2026-08-11/12, both bounced the first live ticket):
    - quantity/limit_price are STRINGS; JSON numbers fail -32602.
    - Fractional shares exist ONLY as type=market + regular_hours; there is
      no fractional limit order. The ticket's limit price stays behind as
      the quote-sanity reference; whole-share orders keep real limits."""
    if order.get('dollar_amount') is not None:
        # Dollar-based buy: market + regular hours only, exactly one of
        # quantity / dollar_amount. The server derives the share count.
        # Buys only — a sell must name the shares it is closing.
        if order['side'] != 'buy':
            raise ValueError(f"{order['ticker']}: dollar_amount on a "
                             f"{order['side']} order — dollar sizing is "
                             f'buy-only')
        params = {
            'account_number': account_number,
            'symbol': order['ticker'], 'side': order['side'],
            'dollar_amount': f"{order['dollar_amount']:.2f}",
            'type': 'market', 'time_in_force': 'gfd',
            'market_hours': 'regular_hours',
        }
        if order.get('ref_id'):
            params['ref_id'] = order['ref_id']
        return params
    fractional = order['shares'] % 1 != 0
    params = {
        'account_number': account_number,
        'symbol': order['ticker'], 'side': order['side'],
        'quantity': format_quantity(order['shares']),
        'type': 'market' if fractional else 'limit',
        'time_in_force': 'gfd',
        'market_hours': 'regular_hours',
    }
    if not fractional:
        params['limit_price'] = f"{order['limit_price']:.2f}"
    if order.get('ref_id'):
        params['ref_id'] = order['ref_id']
    return params


# ------------------------------------------------- live transport (Phase 2)

class RobinhoodTransport:
    """Plain JSON-RPC-over-HTTP MCP client. stdlib only, no LLM.

    The order tool name below is the only occurrence in the repo — Claude
    never calls it (rule 29). Live transmission is a Phase-2 concern; Phase 1
    runs are dry-run + fixture-transport tests. Token comes from
    ROBINHOOD_MCP_TOKEN or the Claude Code OAuth store (best-effort; if
    neither yields one, the executor refuses with this message rather than
    guessing)."""

    def __init__(self, url: str = MCP_URL, token: str | None = None):
        self.url = url
        self.token = token or self._find_token()
        self._id = 0
        self._session_id: str | None = None
        self._account: str | None = None
        self._renewed = False     # one renew-and-retry per transport

    @staticmethod
    def _find_token() -> str:
        tok = os.environ.get('ROBINHOOD_MCP_TOKEN')
        if tok:
            return tok
        try:   # the executor's own self-renewing login (robinhood_auth.py)
            import robinhood_auth
            return robinhood_auth.access_token()
        except Exception as e:   # not set up / refused / offline: fall back
            print(f'executor login unavailable ({e}); trying the Claude Code '
                  f'session', file=sys.stderr)
        try:   # Claude Code stores MCP OAuth tokens in the macOS Keychain
            out = subprocess.run(
                ['security', 'find-generic-password', '-s',
                 'Claude Code-credentials', '-w'],
                capture_output=True, text=True, timeout=10)
            if out.returncode == 0 and out.stdout.strip():
                creds = json.loads(out.stdout)
                for key, val in creds.get('mcpOAuth', {}).items():
                    if 'robinhood' in key.lower():
                        return val.get('accessToken', '')
        except Exception:
            pass
        raise SystemExit(
            'No Robinhood MCP token found. Run `python3 scripts/'
            'robinhood_auth.py login`, set ROBINHOOD_MCP_TOKEN, or ensure '
            'the Claude Code OAuth session exists (claude mcp list). '
            'Refusing to proceed without credentials.')

    def _post(self, message: dict) -> tuple[dict | None, dict]:
        """`_send`, with ONE renew-and-retry when the server rejects the token.

        The stored login can be dead on the server while its local expiry
        still says valid: on 2026-10-12 the scheduled run got a 401 with two
        days left on the clock, reported "login expired", and ran nothing —
        while a forced renewal worked first time with no browser. Expiry is
        the server's call, so a 401 is the trigger, not the local timestamp.
        A 401 means the request was refused before it did anything, and
        orders carry a deterministic ref_id, so the retry cannot double-place.
        """
        import urllib.error
        try:
            return self._send(message)
        except urllib.error.HTTPError as e:
            if e.code != 401 or self._renewed:
                raise
            self._renewed = True
            try:
                import robinhood_auth
                self.token = robinhood_auth.access_token(force=True)
            except Exception as renew_err:
                print(f'login rejected (401) and renewal failed '
                      f'({renew_err})', file=sys.stderr)
                raise e
            print('login rejected (401) — renewed the executor login, '
                  'retrying once', file=sys.stderr)
            return self._send(message)

    def _send(self, message: dict) -> tuple[dict | None, dict]:
        """One JSON-RPC POST. Handles both application/json and SSE response
        bodies (streamable-HTTP MCP servers answer POSTs with a short SSE
        stream). Returns (parsed JSON-RPC payload or None, response headers)."""
        import urllib.request
        headers = {'Content-Type': 'application/json',
                   'Accept': 'application/json, text/event-stream',
                   'Authorization': f'Bearer {self.token}'}
        if self._session_id:
            headers['Mcp-Session-Id'] = self._session_id
        req = urllib.request.Request(self.url, data=json.dumps(message).encode(),
                                     headers=headers)
        with urllib.request.urlopen(req, timeout=30) as resp:
            ctype = resp.headers.get('Content-Type', '')
            raw = resp.read().decode()
            resp_headers = dict(resp.headers)
        if not raw.strip():
            return None, resp_headers
        if 'text/event-stream' in ctype:
            for line in raw.splitlines():        # last data: frame wins
                if line.startswith('data:'):
                    payload = json.loads(line[5:].strip())
            return payload, resp_headers
        return json.loads(raw), resp_headers

    def _ensure_session(self) -> None:
        """MCP streamable-HTTP handshake: initialize → session id →
        notifications/initialized."""
        if self._session_id is not None:
            return
        self._id += 1
        payload, headers = self._post({
            'jsonrpc': '2.0', 'id': self._id, 'method': 'initialize',
            'params': {'protocolVersion': '2025-03-26',
                       'capabilities': {},
                       'clientInfo': {'name': 'execute_ticket',
                                      'version': '1.0'}}})
        if payload and 'error' in payload:
            raise RuntimeError(f'MCP initialize failed: {payload["error"]}')
        self._session_id = headers.get('Mcp-Session-Id', '')
        self._post({'jsonrpc': '2.0',
                    'method': 'notifications/initialized', 'params': {}})

    def _call(self, tool: str, args: dict) -> dict:
        self._ensure_session()
        self._id += 1
        payload, _ = self._post({'jsonrpc': '2.0', 'id': self._id,
                                 'method': 'tools/call',
                                 'params': {'name': tool, 'arguments': args}})
        if payload is None:
            raise RuntimeError(f'{tool}: empty MCP response')
        if 'error' in payload:
            raise RuntimeError(payload['error'])
        content = payload['result'].get('content', [])
        text = next((c['text'] for c in content if c.get('type') == 'text'), '{}')
        try:
            return json.loads(text)
        except ValueError:
            # Surface WHAT came back — the 2026-08-12 re-run failed with a
            # bare 'Expecting value: char 0' that hid the server's response.
            raise RuntimeError(
                f'{tool}: unparseable result text {text[:300]!r} '
                f'(full payload keys: {sorted(payload["result"])})')

    def account_number(self) -> str:
        if self._account is None:
            accts = self._call('get_accounts', {})['data']['accounts']
            agentic = [a for a in accts if a.get('agentic_allowed')]
            if len(agentic) != 1:
                raise SystemExit(f'expected exactly 1 agentic account, '
                                 f'found {len(agentic)} — refusing')
            self._account = agentic[0]['account_number']
        return self._account

    def portfolio(self) -> dict:
        d = self._call('get_portfolio',
                       {'account_number': self.account_number()})['data']
        return {'cash': float(d['cash']), 'equity': float(d['total_value'])}

    def quotes(self, tickers: list[str]) -> dict[str, float]:
        if not tickers:
            return {}
        d = self._call('get_equity_quotes', {'symbols': tickers})['data']
        out = {}
        for r in d.get('results', []):
            q = r.get('quote', {})
            px = q.get('last_trade_price') or q.get('last_non_reg_trade_price')
            if q.get('symbol') and px:
                out[q['symbol']] = float(px)
        return out

    def positions(self) -> dict[str, float]:
        """READ: {ticker: shares} for the agentic account."""
        d = self._call('get_equity_positions',
                       {'account_number': self.account_number()})['data']
        return {p['symbol']: float(p['quantity'])
                for p in d.get('positions', []) if p.get('symbol')}

    def orders(self) -> list[dict]:
        """READ: recent order states, for reconciliation fill-verification."""
        d = self._call('get_equity_orders',
                       {'account_number': self.account_number()})['data']
        return [{'order_id': o.get('id') or o.get('order_id'),
                 'state': o.get('state')} for o in d.get('orders', [])]

    def place_equity_order(self, order: dict) -> dict:
        r = self._call('place_equity_order',     # THE only order-tool call site
                       mcp_order_params(self.account_number(), order))
        ack = extract_order_ack(r)
        out = {'order_id': ack.get('id') or ack.get('order_id'),
               'state': ack.get('state', 'submitted')}
        if not ack:   # unknown shape: keep the evidence in the receipt
            out['raw_response'] = r
        return out


def _load_roster() -> set[str]:
    """Targets allowlist: Include=Y rows of the committed workbook (C2.2)."""
    from openpyxl import load_workbook   # lazy (minimal-CI convention)
    wb = load_workbook(_REPO_ROOT / '00-master' / 'portfolio.xlsx',
                       data_only=False)
    ws = wb['Targets']
    hdr = [c.value for c in ws[2]]
    col = {name: i for i, name in enumerate(hdr)}
    roster = set()
    for row in ws.iter_rows(min_row=3, values_only=True):
        if row[0] and row[0] != 'TOTAL' and row[col['Include?']] == 'Y':
            roster.add(row[0])
    return roster


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description='Validate + transmit a trade ticket')
    ap.add_argument('--ticket', required=True)
    ap.add_argument('--confirm', action='store_true',
                    help='actually transmit (default: dry-run, send nothing)')
    ap.add_argument('--allow-full-turnover', action='store_true')
    args = ap.parse_args()
    res = run(args.ticket, live_dir=LIVE_DIR, roster=_load_roster(),
              transport=RobinhoodTransport(), confirm=args.confirm,
              allow_full_turnover=args.allow_full_turnover)
    sys.exit(0 if not res['failures'] else 1)

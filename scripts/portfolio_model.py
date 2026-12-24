"""Model-portfolio state shared by refresh_targets.py and track_performance.py.

Per Dom's 2026-06-09 decision, the MODEL is the portfolio of record (the
Positions sheet is unused). The model is event-sourced in
tracking/performance-config.json:

  events[0]   initial deployment (2026-05-26, $10,000 notional)
  events[n]   a rebalance: the portfolio marked to that day's value, then
              re-allocated across the pipeline's new target weights

refresh_targets.py logs an event automatically whenever MEMBERSHIP changes
(enter/exit) — weight drift within the same names does NOT rebalance the
model, matching the hysteresis philosophy. The standing assumption, accepted
with the model-only decision: Dom mirrors each membership-changing refresh in
his account around the day it runs. If that slips, the model is a strategy
benchmark rather than an account mirror.

Valuation is chain-linked from prices, not from the dollars stored on each
event: an event's allocations are read as WEIGHTS, and the book switches at
the close of the event's date (the last close on or before it, for a weekend
or holiday). Each event's starting value is the previous book's value at that
close. Before 2026-10-13 the walk re-based each event on the first close ON
OR AFTER its date and trusted the stored dollars, so a weekend event (or one
logged before that day's close) silently dropped a day of return — 2026-08-03,
2026-09-08 and 2026-10-12 all printed flat. Returns use dividend-adjusted
closes (~total return). Names with no price data are carried flat and
flagged, never guessed.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import time

from common import ROOT, flag

CONFIG = ROOT / 'tracking' / 'performance-config.json'

_series_cache: dict[str, object] = {}


def load_cfg() -> dict:
    cfg = json.loads(CONFIG.read_text())
    if 'events' not in cfg:
        # Migrate the original flat schema: deployment becomes event 0.
        cfg['events'] = [{
            'date': cfg['inception'],
            'reason': 'initial deployment (trade plan, prices 2026-05-26)',
            'allocations': {t: m['alloc'] for t, m in cfg.pop('model').items()},
            'cash': cfg['cash'],
        }]
    return cfg


def save_cfg(cfg: dict) -> None:
    CONFIG.write_text(json.dumps(cfg, indent=2) + '\n')


PCONFIG = ROOT / 'tracking' / 'portfolio-config.json'

DEFAULT_PCFG = {
    # Construction-v2 params, spec 2026-08-07 §A1/§B1/§C1. Do NOT tune against
    # the 10-week history that motivated the change (spec Non-goals).
    'sizing': {'mode': 'tier', 'lookback': 60, 'sigma_floor': 0.005,
               'max_weight': 0.12, 'min_weight': 0.03, 'drift_band': 0.25},
    'selection': {'mode': 'score', 'tradable_only': False,
                  'entry_gate': False, 'entry_gate_days': 30},
    'shadows': {'top': 15, 'next': 25, 'tail': 40},
    # Rule 41 (2026-12-24): extra slots beside the Top 25. Default off so a
    # missing key reproduces pre-sleeve membership exactly.
    'frontier_lab_sleeve': {
        'enabled': False, 'slots': 2, 'sub_layer': 'Foundation models',
        'entry_ai': 85.0, 'entry_growth': 70.0,
        'exit_ai': 80.0, 'exit_growth': 60.0,
    },
}


def load_pcfg() -> dict:
    """Construction-v2 config: committed values merged over defaults, so a
    missing file or missing key falls back to current (tier/score) behavior."""
    try:
        raw = json.loads(PCONFIG.read_text())
    except (OSError, ValueError):
        raw = {}
    return {k: {**v, **(raw.get(k) or {})} for k, v in DEFAULT_PCFG.items()}


def _series(ticker: str, earliest: str):
    """Dividend-adjusted close series from `earliest`, cached per run."""
    if ticker not in _series_cache:
        import yfinance as yf  # lazy: keeps the portfolio path offline-importable
        start = (dt.date.fromisoformat(earliest) - dt.timedelta(days=5)).isoformat()
        t = yf.Ticker(ticker)
        hist = t.history(start=start, auto_adjust=False)
        try:
            meta = t.history_metadata or {}
        except Exception:                       # metadata is optional
            meta = {}
        time.sleep(0.2)
        _series_cache[ticker] = _adjusted_closes(ticker, hist, meta)
    return _series_cache[ticker]


def _as_utc(stamp) -> dt.datetime | None:
    """yfinance's regularMarketTime as an aware UTC datetime. It arrives as
    epoch seconds from the raw chart call, but as a pandas Timestamp once
    yfinance has formatted the metadata (seen on GitHub's runners
    2026-10-14: int() on it crashed every refresh)."""
    try:
        if isinstance(stamp, dt.datetime):          # incl. pandas Timestamp
            return (stamp.replace(tzinfo=dt.timezone.utc) if stamp.tzinfo is None
                    else stamp.astimezone(dt.timezone.utc))
        return dt.datetime.fromtimestamp(float(stamp), dt.timezone.utc)
    except (TypeError, ValueError, OverflowError, OSError):
        return None


def _adjusted_closes(ticker: str, hist, meta: dict, now: dt.datetime | None = None):
    """Adjusted closes, made current as soon as the session closes.

    Yahoo serves a fresh session's daily row with a blank adjusted close for
    hours after the bell (2026-10-13: still blank at 21:20 ET), and
    auto_adjust + dropna silently dropped the whole day, so post-close site
    refreshes re-published the prior day. Two repairs, newest day only:
    a blank Adj Close on the LAST row takes that row's raw Close (the
    adjustment factor of the newest bar is 1); and for a US listing whose
    last closed session has no row at all, Yahoo's official closing price
    (`regularMarketPrice` stamped at/after the 16:00 ET close) is appended.
    The official daily bar replaces either on the next run. A US session
    still open has no close, so its running price is dropped (2026-12-14)."""
    import pandas as pd

    if hist is None or hist.empty:
        return None
    col = 'Adj Close' if 'Adj Close' in hist.columns else 'Close'
    s = hist[col].copy()
    if s.iloc[-1] != s.iloc[-1] and hist['Close'].iloc[-1] == hist['Close'].iloc[-1]:
        s.iloc[-1] = hist['Close'].iloc[-1]
        flag(f'{ticker}: {s.index[-1].date()} adjusted close not yet published '
             '— using the raw close')
    s = s.dropna()
    if not s.empty and meta.get('exchangeTimezoneName') == 'America/New_York':
        from series_freshness import last_closed_session
        closed = last_closed_session(now or dt.datetime.now(dt.timezone.utc))
        s = s[s.index.date <= closed]
    price, stamp = meta.get('regularMarketPrice'), meta.get('regularMarketTime')
    if (s.empty or not price or not stamp
            or meta.get('exchangeTimezoneName') != 'America/New_York'):
        return s
    from trading_calendar import ET, close_utc, is_trading_day
    when = _as_utc(stamp)
    if when is None:                    # unrecognised metadata never sinks a run
        flag(f'{ticker}: unreadable regularMarketTime {stamp!r} — official close skipped')
        return s
    day = when.astimezone(ET).date()
    if (day > s.index[-1].date() and is_trading_day(day)
            and when >= close_utc(day)):
        ts = pd.Timestamp(day).tz_localize(s.index.tz) if s.index.tz else pd.Timestamp(day)
        s.loc[ts] = float(price)
        flag(f'{ticker}: {day} daily bar not yet published — using the '
             'official closing price')
    return s


def _base_close(s, d: dt.date) -> float | None:
    """The close an event dated `d` switches at: the last close on or before
    `d` (Friday's for a weekend event), else the first close after it (a name
    that listed later). None when there is no close at all."""
    before = s[s.index.date <= d]
    if not before.empty:
        return float(before.iloc[-1])
    after = s[s.index.date > d]
    return None if after.empty else float(after.iloc[0])


def ret_since(ticker: str, frm: str, earliest: str) -> float | None:
    """Total return from the close an event dated `frm` switches at (see
    _base_close) to the latest close."""
    s = _series(ticker, earliest)
    if s is None or s.empty:
        return None
    base = _base_close(s, dt.date.fromisoformat(frm))
    if not base:
        return None
    return float(s.iloc[-1] / base - 1)


def _event_total(ev: dict) -> float:
    return float(ev.get('cash', 0)) + sum(ev['allocations'].values())


def _book_growth(ev: dict, at: dt.date, inception: str) -> float:
    """Value multiple of event `ev`'s book from its switch close to the last
    close on or before `at`. Names without prices are carried flat."""
    total = _event_total(ev)
    if not total:
        return 1.0
    start = dt.date.fromisoformat(ev['date'])
    g = float(ev.get('cash', 0)) / total
    for t, alloc in ev['allocations'].items():
        w = alloc / total
        s = _series(t, inception)
        base = None if s is None or s.empty else _base_close(s, start)
        upto = None if not base else s[s.index.date <= at]
        if upto is None or upto.empty:
            g += w
            continue
        g += w * float(upto.iloc[-1]) / base
    return g


def event_levels(cfg: dict) -> list[float]:
    """Chain-linked model value at each event's switch close. Level 0 is the
    initial deployment's dollars; every later level is the previous book
    grown to the new event's date — the event's own stored dollars are only
    used as weights."""
    events, inception = cfg['events'], cfg['inception']
    levels = [_event_total(events[0])]
    for prev, ev in zip(events, events[1:]):
        at = dt.date.fromisoformat(ev['date'])
        levels.append(levels[-1] * _book_growth(prev, at, inception))
    return levels


def mark(cfg: dict) -> tuple[float, dict[str, float], list[str]]:
    """(model value now, per-name P&L since last event, names missing prices)."""
    ev = cfg['events'][-1]
    total = _event_total(ev)
    scale = event_levels(cfg)[-1] / total if total else 1.0
    value = float(ev.get('cash', 0)) * scale
    pnl: dict[str, float] = {}
    missing: list[str] = []
    for t, alloc in ev['allocations'].items():
        alloc *= scale              # stored dollars are weights (see module doc)
        r = ret_since(t, ev['date'], cfg['inception'])
        if r is None:
            missing.append(t)
            value += alloc          # carried at event-date value
            flag(f'{t}: no price data — carried at last event value')
        else:
            pnl[t] = alloc * r
            value += alloc * (1 + r)
    return value, pnl, missing


def current_weights(cfg: dict) -> dict[str, float] | None:
    """Mark-to-market weight of each held name as a fraction of model value —
    the drifted 'current' side of the v2-spec-A2 drift band. None if every
    price is missing (never guess; rule 3)."""
    ev = cfg['events'][-1]
    value, pnl, missing = mark(cfg)
    if not value or len(missing) == len(ev['allocations']):
        return None
    return {t: (alloc + pnl.get(t, 0.0)) / value
            for t, alloc in ev['allocations'].items()}


def log_rebalance(cfg: dict, weights: dict[str, float], reason: str,
                  tiers: dict[str, str] | None = None,
                  kind: str = 'membership') -> dict:
    """Mark the model, re-allocate at today's value, append (or same-day
    replace) the event, and persist. `weights` are fractions of total value
    (summing to 1 - cash buffer, as refresh_targets produces them). `tiers` is
    the per-name tier at rebalance time — the baseline the tier-crossing detector
    compares future runs against. `kind` is the machine-readable event type
    (v2 spec A2): membership | tier | resize_monthly | manual_resize |
    sizing_migration_invvol; the human-readable `reason` stays alongside."""
    today = dt.date.today().isoformat()
    value, _, missing = mark(cfg)
    if missing:
        flag(f'rebalance marked with carried values for: {", ".join(missing)}')
    alloc = {t: round(w * value, 2) for t, w in weights.items()}
    event = {'date': today, 'reason': reason, 'kind': kind,
             'allocations': alloc, 'tiers': dict(tiers or {}),
             'cash': round(value - sum(alloc.values()), 2)}
    if cfg['events'] and cfg['events'][-1]['date'] == today:
        cfg['events'][-1] = event       # idempotent same-day re-runs
    else:
        cfg['events'].append(event)
    save_cfg(cfg)
    return event


SERIES = ROOT / 'tracking' / 'performance-series.json'


def ew_roster_events(cfg: dict) -> list[dict]:
    """Chronological [{date, roster}] for the equal-weight benchmark.

    A re-baseline appends a new {date, roster} so the EW series chain-links at
    the splice (old roster before, new roster after) instead of being rewritten
    with hindsight. Legacy configs carrying only the flat `ew_universe` list are
    migrated to a single inception-dated roster."""
    evs = cfg.get('ew_events')
    if not evs:
        return [{'date': cfg['inception'],
                 'roster': list(cfg.get('ew_universe', []))}]
    return sorted(evs, key=lambda e: e['date'])


def chain_linked_growth(events, inception: str, idx):
    """Chain-linked equal-weight growth-of-1 over [{date, roster}] events.

    Extracted from ew_growth (2026-08-07) so the EW benchmark, the EW_ROSTER
    sizing-null shadow (v2 spec A4) and the band shadows (v2 spec C1) share
    one engine. Within each roster period the value is an equal-weight
    (daily-rebalanced at splices) basket of that period's names, re-based to
    the prior period's closing level at the splice — a roster change injects
    NO return on the splice itself and NO look-ahead: dates before a splice
    keep the old roster, the new roster drives returns only after it. The
    trailing ffill never BACKfills, so a shadow whose first event postdates
    inception stays NaN before it (forward-only guarantee, spec C1)."""
    import pandas as pd

    inc_date = dt.date.fromisoformat(inception)

    # growth-of-1 from inception per name, aligned to the calendar;
    # period normalization divides by the anchor value, recovering price ratios.
    def gfull(t):
        s = _series(t, inception)
        if s is None:
            return None
        s = s[s.index.date >= inc_date]
        if s.empty or s.iloc[0] == 0:
            return None
        return (s / s.iloc[0]).reindex(idx).ffill()

    events = sorted(events, key=lambda e: e['date'])
    out = pd.Series(index=idx, dtype=float)
    level = 1.0
    anchor = None                       # prior period's last calendar timestamp
    for i, ev in enumerate(events):
        start = dt.date.fromisoformat(ev['date'])
        end = (dt.date.fromisoformat(events[i + 1]['date'])
               if i + 1 < len(events) else None)
        mask = idx.date >= start
        if end is not None:
            mask &= idx.date < end
        if not mask.any():
            continue
        seg_idx = idx[mask]
        # Optional per-name `weights` (INVVOL_ROSTER shadow, 2026-09-08):
        # a weighted basket instead of equal; names without prices drop
        # out and the survivors re-share their weight pro-rata.
        wts = ev.get('weights') or {}
        parts, ws = [], []
        for t in ev['roster']:
            g = gfull(t)
            if g is None:
                continue
            base = g.loc[anchor] if anchor is not None else g.loc[seg_idx[0]]
            if base != base or base == 0:          # NaN (pre-listing) / zero
                continue
            parts.append(g.reindex(seg_idx) / base)
            ws.append(float(wts.get(t, 1.0)) if wts else 1.0)
        if not parts or sum(ws) <= 0:
            continue
        basket = pd.concat(parts, axis=1)
        seg = level * basket.mul(ws, axis=1).sum(axis=1) / sum(ws)
        out[seg_idx] = seg
        level = float(seg.iloc[-1])
        anchor = seg_idx[-1]
    out = out.ffill()
    return None if out.isna().all() else out


def model_roster_events(cfg: dict) -> list[dict]:
    """[{date, roster}] mirroring the model's actual event history — the
    EW_ROSTER sizing-null (v2 spec A4): same names, same event dates, equal
    weights. MODEL − EW_ROSTER is the standing measure of what the sizing
    rule adds; the permanent tripwire input."""
    return [{'date': ev['date'], 'roster': sorted(ev['allocations'])}
            for ev in cfg['events']]


def ew_growth(cfg: dict, idx=None):
    """Chain-linked equal-weight growth-of-1 series for the EW benchmark
    (see chain_linked_growth for the splice/look-ahead semantics)."""
    inception = cfg['inception']
    if idx is None:
        s = _series('SMH', inception)
        if s is None:
            return None
        s = s[s.index.date >= dt.date.fromisoformat(inception)]
        if s.empty:
            return None
        idx = s.index
    return chain_linked_growth(ew_roster_events(cfg), inception, idx)


def ew_return_since(cfg: dict, frm: str) -> float | None:
    """Chain-linked EW total return from the first close on/after `frm`."""
    ew = ew_growth(cfg)
    if ew is None:
        return None
    sub = ew[ew.index.date >= dt.date.fromisoformat(frm)]
    if sub.empty:
        return None
    return float(ew.iloc[-1] / sub.iloc[0] - 1)


def held_since(events: list[dict], ticker: str) -> str | None:
    """Date of the event that opened `ticker`'s current holding stretch: walk
    back from the latest event while the name stays in the book. A name that
    was sold and bought back dates from the re-entry. None if not held now."""
    since = None
    for ev in reversed(events):
        if ticker not in ev['allocations']:
            break
        since = ev['date']
    return since


def holding_returns(cfg: dict, idx, spy) -> dict:
    """Per-name performance of the current book since each name's entry,
    priced like the model walk: from the close the entry event switches at
    (_base_close) to the latest close. `spy` is growth-of-1 on `idx`.

    {ticker: {since, ret, vs_spy, spark}} — spark is growth-of-1 on each
    calendar date from that base close on (the Positions page sparkline).
    Names without price data are omitted; the page shows a dash."""
    events = cfg['events']
    if not events:
        return {}
    out = {}
    for t in sorted(events[-1]['allocations']):
        since = held_since(events, t)
        s = _series(t, cfg['inception'])
        if s is None or s.empty:
            continue
        d = dt.date.fromisoformat(since)
        before = s[s.index.date <= d]
        base_ts = before.index[-1] if not before.empty else s.index[0]
        base = float(s.loc[base_ts])
        if not base:
            continue
        mask = idx.date >= base_ts.date()
        if not mask.any():
            continue
        path = (s.reindex(idx).ffill()[mask] / base).dropna()
        spy_path = spy.reindex(idx).ffill()[mask]
        ret = float(path.iloc[-1] - 1)
        spy_ret = float(spy_path.iloc[-1] / spy_path.iloc[0] - 1)
        out[t] = {'since': since, 'ret': round(ret, 6),
                  'vs_spy': round(ret - spy_ret, 6),
                  'spark': [round(float(v), 4) for v in path]}
    return out


def _may_overwrite_series(out: dict) -> bool:
    """High-water-mark guard: a rebuild may correct historical values but must
    never DROP a trading day already recorded in the committed series.

    Why (2026-06-27): yfinance intermittently serves the latest bar with a NaN
    close (unsettled adjusted close, esp. over weekends). _series does
    ['Close'].dropna(), so a flickering rebuild comes back one bar SHORTER; the
    daily-refresh.yml `git diff --quiet` guard committed that shorter series and
    bounced the dashboard as_of BACKWARD. Refuse the regression here so every
    caller (cron, /update-dashboard, local) is protected; the next run advances
    once Yahoo settles the close. FORCE_SERIES=1 bypasses for deliberate history
    rebuilds (inception/notional/config changes).
    """
    if os.environ.get('FORCE_SERIES') == '1':
        return True
    if not SERIES.exists():
        return True
    try:
        committed = set(json.loads(SERIES.read_text()).get('dates', []))
    except (ValueError, OSError):
        return True
    dropped = committed - set(out['dates'])
    if dropped:
        flag(f"series: rebuild ends {out['as_of']} but committed series records "
             f"{len(dropped)} later/intermediate bar(s) "
             f"({', '.join(sorted(dropped))}) — refusing to drop recorded "
             f"trading day(s) (yfinance latest-close flicker); keeping committed "
             f"series. Set FORCE_SERIES=1 to override for a deliberate rebuild.")
        return False
    return True


def build_daily_series(cfg: dict) -> dict | None:
    """Daily valuation series since inception, written to SERIES.

    Model values are DOLLARS (event-sourced walk: within each event period,
    value = cash + sum(alloc * price/price_at_event_start), missing-price
    names carried flat). Benchmarks are growth-of-1 from inception. The site
    exporter rescales both to the $10k notional base.
    """
    import pandas as pd

    inception = cfg['inception']
    inc_date = dt.date.fromisoformat(inception)

    def growth(t):
        s = _series(t, inception)
        if s is None:
            return None
        s = s[s.index.date >= inc_date]
        return None if s.empty else s / s.iloc[0]

    smh, qqq, spy = growth('SMH'), growth('QQQ'), growth('SPY')
    if smh is None or qqq is None or spy is None:
        flag('series: benchmark price data unavailable — series not built')
        return None
    idx = smh.index

    ew = ew_growth(cfg, idx)
    if ew is None:
        flag('series: no EW universe price data — series not built')
        return None

    # Chain-linked walk (module doc): within an event's period the book is
    # its weights grown from the event's switch close; the period's level is
    # the previous book's value at that close (event_levels).
    model = pd.Series(0.0, index=idx)
    events = cfg['events']
    levels = event_levels(cfg)
    for i, ev in enumerate(events):
        start = dt.date.fromisoformat(ev['date'])
        end = (dt.date.fromisoformat(events[i + 1]['date'])
               if i + 1 < len(events) else None)
        mask = (idx.date > start) if i else (idx.date >= start)
        if end is not None:
            mask &= (idx.date <= end)
        if not mask.any():
            continue
        total = _event_total(ev)
        scale = levels[i] / total if total else 0.0
        seg = pd.Series(float(ev.get('cash', 0)) * scale, index=idx[mask])
        for t, alloc in ev['allocations'].items():
            s = _series(t, inception)
            base = None if s is None or s.empty else _base_close(s, start)
            if not base:
                seg += alloc * scale    # carried flat (no price data)
                continue
            seg += alloc * scale * (s.reindex(idx).ffill()[mask]
                                    / base).fillna(1.0)
        model[idx[mask]] = seg

    # v2 shadows (spec A4/C1): EW_ROSTER = the sizing-null twin of the model's
    # own event history; BAND_* = forward-only rank-band scouts from
    # cfg['shadow_events'] (maintained by refresh_targets). NaN before a
    # shadow's first event (pre-deploy) becomes JSON null — never backfilled.
    shadows = {}
    ew_roster = chain_linked_growth(model_roster_events(cfg), inception, idx)
    if ew_roster is not None:
        shadows['EW_ROSTER'] = ew_roster
    for name, evs in (cfg.get('shadow_events') or {}).items():
        s = chain_linked_growth(evs, inception, idx)
        if s is not None:
            shadows[name] = s

    def pad(series):
        return [None if v != v else round(float(v), 6) for v in series]

    out = {
        'start': inception,
        'as_of': str(idx[-1].date()),
        'dates': [str(d.date()) for d in idx],
        'model': [round(float(v), 2) for v in model],
        'bench': {
            'SMH': [round(float(v), 6) for v in smh.reindex(idx).ffill()],
            'QQQ': [round(float(v), 6) for v in qqq.reindex(idx).ffill()],
            'SPY': [round(float(v), 6) for v in spy.reindex(idx).ffill()],
            'EW': [round(float(v), 6) for v in ew],
            **{name: pad(s) for name, s in shadows.items()},
        },
        'holdings': holding_returns(cfg, idx, spy),
    }
    strict = [out['model']] + [out['bench'][k]
                               for k in ('SMH', 'QQQ', 'SPY', 'EW')]
    if any(v != v for series in strict for v in series):
        flag('series: NaN in output — series not written')
        return None
    if not _may_overwrite_series(out):
        return None
    SERIES.write_text(json.dumps(out) + '\n')
    return out

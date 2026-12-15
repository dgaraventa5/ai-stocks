"""Gate + staleness audit for SUBJECTIVE ratings (built 2026-06-10).

Why this exists: the Layer 1 re-rating (2026-06-10) found that names were
carrying high AI-Thesis ratings with thesis.md files that were the untouched
template -- i.e. ratings assigned by sub-layer pattern-match, never backed by
per-name research. Same failure that hit Layer 2 in May. Objective inputs have
an earnings-triggered refresh (CLAUDE.md rule 9); subjective ratings had NO
trigger and no gate. This closes both gaps. See CLAUDE.md rule 12.

Three classes:
  GATE  (hard) -- name carries subjective ratings but thesis.md is unpopulated
                  (substantially the template). These ratings are unbacked.
                  Exit code is nonzero if any exist, so this can gate scoring.
  STALE (soft) -- name is rated + thesis populated, but its most recent Rating
                  Audit entry is older than --stale-days (default 90).
  EXPIRED -- no populated thesis, and the newest briefing is past that same
                  window (rule 12: a briefing only counts inside it). Split by
                  held / top 25 / rest. Held and top-25 names fail the gate
                  (Dom, 2026-11-02): they are the names the model trades. The
                  rest are reported only. If the held / top-25 lookup fails,
                  the exit code is nonzero, because "could not check" must not
                  read as clean.

The 90-day rotation covers the names that can trade soon: holdings and the top
40 tradable ranks (Dom, 2026-12-14: four briefings a week cannot cover 190
names). The rest are refreshed when they report earnings, and get a briefing
when something material puts them in the research queue (--queue).

A thesis is "populated" if it has >MIN_ADDED bytes of content beyond the
template baseline (read live from templates/per-stock-template.md so the
threshold tracks template edits). Brace count is reported for context.

Usage:
  python3 scripts/audit_rating_integrity.py                 # full report
  python3 scripts/audit_rating_integrity.py --layer 01      # one layer
  python3 scripts/audit_rating_integrity.py --summary       # one-line counts
  python3 scripts/audit_rating_integrity.py --stale-days 60
  python3 scripts/audit_rating_integrity.py --stalest 5     # next N to research
  python3 scripts/audit_rating_integrity.py --queue NBIS --why "..."
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
from pathlib import Path

from openpyxl import load_workbook

from common import ROOT
from portfolio_sizing import is_tradable

XLSX = ROOT / '00-master' / 'ai_supply_chain_scoring.xlsx'
TEMPLATE = ROOT / 'templates' / 'per-stock-template.md'
AI_COLS = [20, 21, 22, 23, 24]   # D1..D5
ROTATION_N = 40                  # ranks kept inside the 90-day rotation
MIN_ADDED = 400                  # bytes beyond template baseline = "worked on"


def template_baseline() -> int:
    return TEMPLATE.stat().st_size if TEMPLATE.exists() else 3789


def thesis_populated(ticker: str, baseline: int) -> bool:
    """A thesis counts as populated if it has >MIN_ADDED bytes beyond template."""
    f = ROOT / 'per-stock' / ticker / 'thesis.md'
    return f.exists() and (f.stat().st_size - baseline) >= MIN_ADDED


def newest_briefing_age(ticker: str, today: dt.date) -> int | None:
    """Days since the newest context-YYYY-MM-DD.md briefing, or None if none.

    /refresh-context writes per-name research to context-{date}.md (thesis.md
    only changes on material shifts, per CLAUDE.md rule 6), so a recent briefing
    is valid evidence the ratings are research-backed."""
    d = ROOT / 'per-stock' / ticker
    if not d.exists():
        return None
    best = None
    for f in d.glob('context-*.md'):
        try:
            day = dt.date.fromisoformat(f.stem.replace('context-', ''))
        except ValueError:
            continue
        age = (today - day).days
        best = age if best is None else min(best, age)
    return best


def last_audit_dates(wb) -> dict[str, str]:
    """ticker -> most recent Rating Audit date (ISO string). A calculated
    momentum rating is not a review of the company, so it does not count."""
    out: dict[str, str] = {}
    a = wb['Rating Audit']
    for row in a.iter_rows(min_row=2, values_only=True):
        d, tkr = row[0], row[1]
        if not tkr:
            continue
        if len(row) > 7 and row[7] == 'Auto' and str(row[2]).startswith('M'):
            continue
        ds = d.isoformat() if isinstance(d, (dt.date, dt.datetime)) else str(d)
        if ds and (tkr not in out or ds > out[tkr]):
            out[tkr] = ds
    return out


def audit(layer_filter=None, stale_days=90):
    wb = load_workbook(XLSX, data_only=True)
    ws = wb['Watchlist']
    baseline = template_baseline()
    audits = last_audit_dates(wb)
    today = dt.date.today()

    rows = []
    for r in range(2, ws.max_row + 1):
        tkr = ws.cell(row=r, column=1).value
        if not tkr:
            continue
        layer = str(ws.cell(row=r, column=3).value or '')
        if layer_filter and not layer.startswith(layer_filter):
            continue
        rated = any(ws.cell(row=r, column=c).value not in (None, '') for c in AI_COLS)
        if not rated:
            continue
        # Untradeable names are benchmarks only (rule 30 amendment
        # 2026-11-20, Dom): their objective data ranks the tradable peers,
        # but their own ratings move only their own score, which never
        # trades. No research rotation, no gate, no stale flag for them.
        if not is_tradable(tkr):
            continue
        has_thesis = thesis_populated(tkr, baseline)
        brief_age = newest_briefing_age(tkr, today)
        last = audits.get(tkr)
        audit_age = (today - dt.date.fromisoformat(last[:10])).days if last else None
        # Backed = a durable thesis OR any per-name research briefing exists.
        backed = has_thesis or (brief_age is not None)
        # Review age = freshest evidence of an actual review pass.
        ages = [a for a in (brief_age, audit_age) if a is not None]
        review_age = min(ages) if ages else None
        gate = not backed
        stale = backed and (review_age is None or review_age > stale_days)
        backing = ('thesis' if has_thesis
                   else f'brief {brief_age}d' if brief_age is not None
                   else 'NONE')
        expired = (not has_thesis and brief_age is not None
                   and brief_age > stale_days)
        rows.append(dict(tkr=tkr, layer=layer[:2], backing=backing,
                         last=last, age=review_age, gate=gate, stale=stale,
                         expired=expired))
    return rows


def _held_and_top() -> tuple[set[str], set[str]]:
    """Current Targets names, and the top 25 tradable ranks."""
    from earnings_sentinel import _holdings, build_scope, latest_ranked_rows
    return set(_holdings()), set(build_scope([], latest_ranked_rows()))


def _in_rotation() -> set[str]:
    """Holdings plus the top ROTATION_N tradable ranks."""
    from earnings_sentinel import _holdings, build_scope, latest_ranked_rows
    return set(build_scope(_holdings(), latest_ranked_rows(), top_n=ROTATION_N))


def research_queue(today: dt.date) -> dict[str, dict]:
    """Names something material happened to. An entry clears itself once the
    name has a briefing written on or after the day it was queued."""
    path = ROOT / 'tracking' / 'research-queue.json'
    entries = json.loads(path.read_text()) if path.exists() else {}
    out = {}
    for t, e in entries.items():
        age = newest_briefing_age(t, today)
        if age is None or today - dt.timedelta(days=age) < dt.date.fromisoformat(e['added']):
            out[t] = e
    return out


def queue_name(ticker: str, why: str, today: dt.date) -> None:
    live = research_queue(today)
    live[ticker] = {'added': str(today), 'why': why}
    (ROOT / 'tracking' / 'research-queue.json').write_text(
        json.dumps(live, indent=1, sort_keys=True) + '\n')


def split_expired(rows, held, top) -> dict[str, list[str]]:
    """Expired names by group. A held name counts as held even if also top 25."""
    names = sorted(x['tkr'] for x in rows if x.get('expired'))
    return {'held': [t for t in names if t in held],
            'top': [t for t in names if t in top and t not in held],
            'rest': [t for t in names if t not in held and t not in top]}


def expired_line(rows) -> tuple[str, dict[str, list[str]] | None]:
    count = sum(1 for x in rows if x.get('expired'))
    try:
        held, top = _held_and_top()
    except Exception as e:     # main() fails the exit code on a None split
        return f"{count} EXPIRED (split unavailable: {type(e).__name__})", None
    groups = split_expired(rows, held, top)
    return (f"{count} EXPIRED (held {len(groups['held'])}, top 25 "
            f"{len(groups['top'])}, rest {len(groups['rest'])})"), groups


def block_expired(rows, groups) -> list[str]:
    """Expired held and top-25 names fail the gate; mark them so --stalest
    puts them first. Returns the names marked."""
    names = set(groups['held']) | set(groups['top']) if groups else set()
    for x in rows:
        if x['tkr'] in names:
            x['gate'] = True
            x['backing'] = f"EXPIRED {x['backing']}"
    return sorted(names)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--layer', default=None, help='filter, e.g. 01')
    ap.add_argument('--stale-days', type=int, default=90)
    ap.add_argument('--summary', action='store_true')
    ap.add_argument('--stalest', type=int, default=0,
                    help='print the next N names to research')
    ap.add_argument('--queue', metavar='TICKER',
                    help='put a name at the front of the research rotation')
    ap.add_argument('--why', default='')
    args = ap.parse_args()
    today = dt.date.today()
    if args.queue:
        if not args.why:
            ap.error('--queue needs --why')
        queue_name(args.queue.upper(), args.why, today)
        print(f'queued {args.queue.upper()}: {args.why}')
        return 0

    rows = audit(args.layer, args.stale_days)
    expired_text, expired_groups = expired_line(rows)
    blocked = block_expired(rows, expired_groups)
    try:
        rotation = _in_rotation()
    except Exception:          # already UNCHECKED below; treat every name as due
        rotation = {x['tkr'] for x in rows}
    inside = [x for x in rows if x['tkr'] in rotation]
    gates = [x for x in rows if x['gate']]
    stales = [x for x in inside if x['stale']]
    unchecked = expired_groups is None
    failing = bool(gates) or unchecked

    if args.stalest:
        # Gate violations, then the queue, then the rotation oldest first,
        # then everyone else. A new briefing resets a name's age, so the
        # rotation balances itself across runs.
        queued = research_queue(today)

        def place(x):
            group = (0 if x['gate'] else 1 if x['tkr'] in queued
                     else 2 if x['tkr'] in rotation else 3)
            return group, -(10 ** 9 if x['age'] is None else x['age'])

        ranked = sorted(rows, key=place)
        for x in ranked[:args.stalest]:
            print(x['tkr'])
        return 0

    scope = f"layer {args.layer}" if args.layer else "all layers"
    if args.summary:
        print(f"rating-integrity ({scope}): {len(rows)} rated names | "
              f"{len(gates) - len(blocked)} UNGATED (no research) | "
              f"{len(blocked)} EXPIRED held/top 25 (gate) | {len(stales)} overdue of "
              f"{len(inside)} in the {args.stale_days}-day rotation | "
              f"{len(rows) - len(inside)} refreshed on earnings | {expired_text}")
        if unchecked:
            print("UNCHECKED: could not read holdings and the top 25, so "
                  "expired research there was not checked")
        return 1 if failing else 0

    print(f"=== Subjective-rating integrity audit — {scope} "
          f"({len(rows)} rated names) ===\n")
    print(f"GATE violations — rated with no thesis and no research briefing, "
          f"or a held / top-25 name whose only briefing is past "
          f"{args.stale_days}d ({len(gates)}):")
    if gates:
        print(f"  {'Tkr':<6}{'Lyr':<4}{'backing':<20}{'last rated':<12}")
        for x in sorted(gates, key=lambda x: x['layer']):
            print(f"  {x['tkr']:<6}{x['layer']:<4}{x['backing']:<20}"
                  f"{x['last'] or '—':<12}")
    else:
        print("  none")

    print(f"\nOVERDUE — in the rotation, last reviewed >{args.stale_days}d ago "
          f"({len(stales)}):")
    if stales:
        print(f"  {'Tkr':<6}{'Lyr':<4}{'last rated':<12}{'age':>5}")
        for x in sorted(stales, key=lambda x: -(x['age'] or 0)):
            print(f"  {x['tkr']:<6}{x['layer']:<4}{x['last'] or '—':<12}{x['age']!s:>5}")
    else:
        print("  none")

    print(f"\nEXPIRED — no populated thesis, newest briefing older than "
          f"{args.stale_days}d: {expired_text}")
    if expired_groups:
        for label, key in (('held', 'held'), ('top 25', 'top')):
            if expired_groups[key]:
                print(f"  {label}: {' '.join(expired_groups[key])}")

    if unchecked:
        print("  UNCHECKED: could not read holdings and the top 25, so expired "
              "research there was not checked")

    print(f"\nGATE blocks scoring. Run /refresh-context on gate names before "
          f"trusting their AI ratings. Exit nonzero = {len(gates)} gate "
          f"violation(s){' or an unchecked lookup' if unchecked else ''}.")
    return 1 if failing else 0


if __name__ == '__main__':
    raise SystemExit(main())

#!/usr/bin/env python3
"""Rating changes a scheduled run may make by itself (CLAUDE.md rule 37,
2026-12-14).

Dom approved 100 of the first 103 rating proposals, so the routine ones no
longer wait for a click. Two kinds are applied:

  calculated — momentum (M1-M3) measured by momentum_ratings.py
  checked    — any other dimension, when a filing supports it and a second
               reader, not shown the first rating, lands on the same number

Anything else becomes a proposal for Dom, above all a change that would alter
what the portfolio holds. Every applied change has a Rating Audit row and a
line in tracking/rating-changes.jsonl, and `undo` reverses it.

  apply_ratings.py rate --ticker NOW --dim R1 --to 4 --second 4 --final \\
      --confidence High --source "10-K acc. ..." --why "Band 4 ..."
  apply_ratings.py recent --days 7        the weekly summary's table
  apply_ratings.py undo 2026-12-19:NOW:R1 --note "why"

Then run `recalc_watchlist.py --sync`. Never edits the rubric, bands or holds.
"""
from __future__ import annotations

import argparse
import copy
import datetime as dt
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOOK_REL = "00-master/ai_supply_chain_scoring.xlsx"

DIM_COLS = {"D1": 20, "D2": 21, "D3": 22, "D4": 23, "D5": 24,
            "M1": 26, "M2": 27, "M3": 28,
            "R1": 31, "R2": 32, "R3": 33, "R4": 34, "R5": 38}
DIM_NAMES = {"D1": "AI Revenue", "D2": "Supply Chain Position", "D3": "Moat",
             "D4": "Capacity", "D5": "AI Buildout Tie", "M1": "EPS Revisions",
             "M2": "Relative Strength", "M3": "Insider Activity",
             "R1": "Customer Concentration", "R2": "Geographic Risk",
             "R3": "Balance Sheet Risk", "R4": "Regulatory Risk",
             "R5": "Disruption Risk"}
AUTO_TYPE = "Auto"
MAX_STEPS = 2                   # a bigger jump in one reading is worth a look
UNDO_HOLDS_DAYS = 60            # an undone value is not re-applied for this long
# Claude is made by Anthropic, so it checks facts on ANT but never rates it
# (rule 38 amendment, 2026-11-21).
CONFLICTED = {"ANT"}
CHANGES_HOLDINGS = "it would change what the portfolio holds"
PRIMARY = re.compile(r"\b\d{10}-?\d{2}-?\d{6}\b|sec\.gov|\b(10-K|10-Q|8-K|20-F|6-K)\b", re.I)


def refusal(c: dict) -> str:
    """Why this change is Dom's to make, or '' if a run may apply it. Does not
    cover the portfolio effect, which apply() measures."""
    if c["dim"] not in DIM_COLS or c["new"] not in (1, 2, 3, 4, 5):
        return "a rating is 1 to 5 on a known dimension"
    if c["ticker"] in CONFLICTED:
        return f"Claude has a conflict of interest on {c['ticker']}"
    if c["kind"] == "calculated":
        return "" if c["dim"].startswith("M") else "only momentum is calculated"
    if c.get("second") != c["new"]:
        return f"the second reader said {c.get('second')}, not {c['new']}"
    if not PRIMARY.search(str(c.get("source", ""))):
        return "no primary source (filing) cited"
    if not str(c.get("confidence", "")).lower().startswith(("high", "med")):
        return "confidence is below medium"
    if not c.get("final"):
        return "the event behind it is not final yet"
    if c.get("old") is not None and abs(c["new"] - c["old"]) > MAX_STEPS:
        return f"moves {abs(c['new'] - c['old'])} steps at once"
    return ""


class Book:
    """The Watchlist's inputs in memory, re-scorable after a rating change."""

    def __init__(self, root: Path, today: dt.date | None = None):
        import recalc_watchlist as rw
        from frontier_lab_sleeve import merged
        from openpyxl import load_workbook
        from portfolio_sizing import is_tradable
        from portfolio_theses import portfolio_tickers
        from refresh_targets import load_params
        self.rw, self.root, self.today = rw, root, today or dt.date.today()
        self.rows, self.metrics, self.weights = rw.load_inputs(str(root / BOOK_REL))
        self.index = {r["ticker"]: r for r in self.rows}
        cfg = json.loads((root / "tracking/portfolio-config.json").read_text())
        sel = cfg.get("selection", {})
        if sel.get("mode") != "rank":
            raise SystemExit("apply_ratings only understands rank selection")
        self.tradable = is_tradable if sel.get("tradable_only") else (lambda t: True)
        # Days a briefing stays fresh enough to enter on; None = gate off (rule 35).
        self.gate_days = (int(sel.get("entry_gate_days", 30))
                          if sel.get("entry_gate") else None)
        self.sleeve = merged(cfg.get("frontier_lab_sleeve"))
        wb = load_workbook(root / "00-master/portfolio.xlsx", data_only=True)
        params = load_params(wb["Sizing Rules"])
        self.n, self.m = int(params["Entry rank"]), int(params["Exit rank"])
        self.held = set(portfolio_tickers(root))

    @staticmethod
    def _slot(dim: str) -> tuple[str, int]:
        key = {"D": "ai_inputs", "M": "mom_inputs", "R": "risk_inputs"}[dim[0]]
        return key, int(dim[1]) - 1

    def rating(self, ticker: str, dim: str):
        key, i = self._slot(dim)
        return self.index[ticker][key][i]

    def with_changes(self, changes: list[dict]) -> "Book":
        new = copy.copy(self)
        new.index = dict(self.index)
        for c in changes:
            key, i = self._slot(c["dim"])
            row = dict(new.index[c["ticker"]])
            row[key] = list(row[key])
            row[key][i] = c["new"]
            new.index[c["ticker"]] = row
        new.rows = [new.index[r["ticker"]] for r in self.rows]
        return new

    def scores(self) -> dict[str, dict]:
        """Ticker -> its recalc row, for every name that has a total."""
        out = {}
        for r in self.rows:
            x = self.rw._assemble(r, self.metrics[r["row"]], self.weights)
            if x["TOTAL"] is not None:
                out[r["ticker"]] = x
        return out

    def totals(self) -> dict[str, float]:
        return {t: x["TOTAL"] for t, x in self.scores().items()}


def ranked(book: Book) -> list[str]:
    """Tradable names in the order the model selects them."""
    from portfolio_sizing import rank_by_score
    live = [{"ticker": t, "TOTAL": v} for t, v in book.totals().items()
            if book.tradable(t)]
    return rank_by_score(live, book.held)


def outlook(book: Book) -> tuple[list[str], list[str], dict[str, str]]:
    """What refresh_targets would do now, decided with its own helpers:
    (names entering, holdings whose exit clock runs or that leave the sleeve,
    {name inside the entry line but held back by the rule-35 gate: why}).

    Left out because each errs toward asking Dom: the max-positions ceiling and
    Override=EXCLUDE (a barred name still counts as an entry), and the
    stale-price check (it needs the network)."""
    from entry_gate import entry_block
    from frontier_lab_sleeve import (extra_holders, meets_entry, meets_hold,
                                     pick_entrants)
    from portfolio_sizing import topn_membership
    scores, order = book.scores(), ranked(book)
    rank = {t: i + 1 for i, t in enumerate(order)}
    _, qualified, exiting = topn_membership(book.held, order, book.n, book.m)
    waiting: dict[str, str] = {}

    def blocked(t: str) -> bool:
        why = (None if book.gate_days is None else
               entry_block(t, str(book.today), book.root, book.gate_days))
        if why:
            waiting[t] = why
        return bool(why)

    entered = [t for t in qualified if not blocked(t)]
    if book.sleeve["enabled"]:                                      # rule 41
        exiting = [t for t in exiting
                   if t not in rank or not meets_hold(scores[t], book.sleeve)]
        inside = [t for t in book.held if t not in exiting] + entered
        slots = int(book.sleeve["slots"]) - len(extra_holders(
            inside, scores, lambda t: t in rank and rank[t] <= book.m, book.sleeve))
        labs = [scores[t] for t in order if t not in book.held
                and t not in qualified and meets_entry(scores[t], book.sleeve)]
        for x in pick_entrants(labs, len(labs)):
            if slots <= 0:
                break
            if not blocked(x["ticker"]):
                entered.append(x["ticker"])
                slots -= 1
    return sorted(entered), sorted(exiting), waiting


def signature(book: Book) -> tuple:
    """What the model would do now: who may enter, whose exit clock runs."""
    entered, exiting, _ = outlook(book)
    return tuple(entered), tuple(exiting)


def _dom_reviews_first(book: Book, ticker: str) -> bool:
    """True when Dom is still to be asked before this held-back name can enter:
    its hold has an expiry, and the inbox has not yet raised it. A stale
    briefing has no such stop: any run may refresh it, and the name goes in."""
    from dom_inbox import HOLD_WARN_DAYS
    from entry_gate import load_holds
    try:
        expires = dt.date.fromisoformat(load_holds(book.root)[ticker]["expires"])
    except (KeyError, TypeError, ValueError):
        return False
    return (expires - book.today).days > HOLD_WARN_DAYS


def effect(before: Book, after: Book) -> tuple[str, bool]:
    """(why Dom must decide this change or '', whether holdings change now).

    A change that lifts a held-back name inside the entry line moves nothing
    today, but the name enters when the block goes. It passes only if Dom will
    be asked about that block first; otherwise the rating is his to decide."""
    b, a = outlook(before), outlook(after)
    if a[:2] != b[:2]:
        return CHANGES_HOLDINGS, True
    for t in sorted(set(a[2]) - set(b[2])):
        if not _dom_reviews_first(after, t):
            return f"{t} would enter once this clears: {a[2][t]}", False
    return "", False


# ── the change log ──────────────────────────────────────────────────────────

def _log_path() -> Path:
    return ROOT / "tracking" / "rating-changes.jsonl"


def _history() -> list[dict]:
    try:
        return [json.loads(ln) for ln in _log_path().read_text().splitlines() if ln]
    except OSError:
        return []


def _append_log(entries: list[dict]) -> None:
    with _log_path().open("a") as f:
        for e in entries:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")


def _undone_recently(c: dict, today: dt.date, history: list[dict]) -> bool:
    by_id = {e["id"]: e for e in history if "undoes" not in e}
    for e in history:
        u = by_id.get(e.get("undoes"))
        if (u and (u["ticker"], u["dim"], u["new"]) == (c["ticker"], c["dim"], c["new"])
                and (today - dt.date.fromisoformat(e["date"])).days <= UNDO_HOLDS_DAYS):
            return True
    return False


def recent(days: int, today: dt.date | None = None) -> list[dict]:
    """Applied changes of the last `days` days that still stand."""
    today = today or dt.date.today()
    history = _history()
    undone = {e["undoes"] for e in history if "undoes" in e}
    return [e for e in history if "undoes" not in e and e["id"] not in undone
            and (today - dt.date.fromisoformat(e["date"])).days <= days]


# ── writing ─────────────────────────────────────────────────────────────────

def _write(changes: list[dict], today: dt.date, typ: str) -> None:
    from openpyxl import load_workbook
    path = ROOT / BOOK_REL
    wb = load_workbook(path, data_only=False)
    ws, audit = wb["Watchlist"], wb["Rating Audit"]
    rows = {ws.cell(r, 1).value: r for r in range(2, ws.max_row + 1)}
    for c in changes:
        cell = ws.cell(rows[c["ticker"]], DIM_COLS[c["dim"]])
        assert cell.value == c["old"], f"{c['ticker']} {c['dim']} changed underneath"
        cell.value = c["new"]
        how = {"calculated": "calculated", "checked": "two readings agree"}.get(
            c["kind"], c["kind"])
        audit.append([str(today), c["ticker"], c["dim"], c["new"],
                      f"{c['old']}->{c['new']} ({how}). {c['why']}",
                      c["source"], c.get("confidence", ""), typ])
    wb.save(path)


def _propose(c: dict, reason: str, book: Book, moves: bool, today: dt.date) -> bool:
    """Append a proposal for Dom, unless the same one is already open."""
    from dom_inbox import is_open, parse_proposals
    path = ROOT / "tracking" / "rating-proposals.md"
    text = path.read_text()
    if any(is_open(p) and (p["ticker"], p["dim"], p["new"]) ==
           (c["ticker"], c["dim"], c["new"]) for p in parse_proposals(text)):
        return False
    after = book.with_changes([c])
    t, a, b = c["ticker"], ranked(book), ranked(after)
    place = (f"rank {a.index(t) + 1} → {b.index(t) + 1}" if t in a
             else "not tradable, so unranked")
    path.write_text(text.rstrip("\n") + f"""

## {today} — {t} — {c['dim']} {DIM_NAMES[c['dim']]} {c['old']} → {c['new']}  (confidence {c.get('confidence') or 'Med'})
Event: {c['source']}
Why: {c['why'].rstrip('.')}. Left for Dom because {reason}.
Effect if approved: Total {book.totals()[t]:.2f} → {after.totals()[t]:.2f}, {place}; membership change: {'YES' if moves else 'no'}. Single change in isolation.
Status: PROPOSED
""")
    return True


def apply(changes: list[dict], today: dt.date | None = None, check=refusal,
          dry_run: bool = False) -> dict:
    """Apply what a run may apply; propose the rest. Returns
    {'applied': [...], 'needs_dom': [...]}."""
    today = today or dt.date.today()
    book, history = Book(ROOT, today), _history()
    todo, needs = [], []
    for c in changes:
        c = {**c, "old": book.rating(c["ticker"], c["dim"])}
        if c["new"] == c["old"] or _undone_recently(c, today, history):
            continue
        why = check(c)
        if why:
            needs.append((c, why, effect(book, book.with_changes([c]))[1]))
        else:
            todo.append(c)
    # One at a time only if the batch as a whole moves the portfolio line, so
    # the names that do not touch it still go through.
    ok = todo
    if effect(book, book.with_changes(todo))[0]:
        ok = []
        for c in todo:
            why, moves = effect(book, book.with_changes(ok + [c]))
            if why:
                needs.append((c, why, moves))
            else:
                ok.append(c)
    if not dry_run:
        if ok:
            _write(ok, today, AUTO_TYPE)
            _append_log([{"id": f"{today}:{c['ticker']}:{c['dim']}", "date": str(today),
                          **{k: c.get(k) for k in ("ticker", "dim", "old", "new", "kind",
                                                   "confidence", "source", "why")}}
                         for c in ok])
        for c, why, moves in needs:
            _propose(c, why, book, moves, today)
    return {"applied": ok, "needs_dom": [{**c, "reason": why} for c, why, _ in needs]}


def undo(change_id: str, note: str, today: dt.date | None = None) -> None:
    """Put a rating back. Dom's call, so the audit row is an Override."""
    today = today or dt.date.today()
    match = [e for e in _history() if e.get("id") == change_id and "undoes" not in e]
    if not match:
        raise SystemExit(f"no applied change {change_id}")
    e = match[-1]
    _write([{**e, "old": e["new"], "new": e["old"], "kind": "undone by Dom",
             "why": note, "source": f"tracking/rating-changes.jsonl {change_id}",
             "confidence": "High"}], today, "Override")
    _append_log([{"id": f"undo:{change_id}", "date": str(today),
                  "undoes": change_id, "note": note}])


def report(out: dict) -> str:
    lines = [f"applied {len(out['applied'])}, left for Dom {len(out['needs_dom'])}"]
    for c in out["applied"]:
        lines.append(f"  {c['ticker']:<6}{c['dim']} {c['old']} → {c['new']}  {c['why']}")
    for c in out["needs_dom"]:
        lines.append(f"  DOM {c['ticker']:<6}{c['dim']} {c['old']} → {c['new']}  ({c['reason']})")
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("rate")
    r.add_argument("--ticker", required=True)
    r.add_argument("--dim", required=True, choices=sorted(DIM_COLS))
    r.add_argument("--to", type=int, required=True)
    r.add_argument("--second", type=int, help="the independent reader's rating")
    r.add_argument("--final", action="store_true",
                   help="the event is final (no pending ruling, vote or close)")
    r.add_argument("--confidence", required=True)
    r.add_argument("--source", required=True)
    r.add_argument("--why", required=True)
    r.add_argument("--dry-run", action="store_true")
    rc = sub.add_parser("recent")
    rc.add_argument("--days", type=int, default=7)
    u = sub.add_parser("undo")
    u.add_argument("id")
    u.add_argument("--note", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "rate":
        print(report(apply([{"ticker": a.ticker.upper(), "dim": a.dim, "new": a.to,
                             "kind": "checked", "second": a.second, "final": a.final,
                             "confidence": a.confidence, "source": a.source,
                             "why": a.why}], dry_run=a.dry_run)))
    elif a.cmd == "recent":
        for c in recent(a.days):
            print(f"| {c['ticker']} | {c['dim']} {DIM_NAMES[c['dim']]} | "
                  f"{c['old']} → {c['new']} | {c['why']} | `{c['id']}` |")
    else:
        undo(a.id, a.note)
        print(f"undone {a.id}; now run recalc_watchlist.py --sync")
    return 0


if __name__ == "__main__":
    sys.exit(main())

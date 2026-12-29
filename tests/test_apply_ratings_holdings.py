"""apply_ratings must judge "would this change what the portfolio holds" the way
refresh_targets decides it (rules 28, 35, 37, 41).

On 2026-12-28 it called CMI an entry (on a rule-35 hold), RMBS an entry (59-day
old briefing) and ANT an exit (kept by the rule-41 sleeve). None was real. The
book here is synthetic, so the live scores cannot move these tests.
"""
import datetime as dt
import json

import openpyxl
import pytest

import apply_ratings as ar
import dom_inbox
import refresh_targets as rt
from frontier_lab_sleeve import merged

TODAY = dt.date.today()          # refresh_targets always judges as of today
LAB = "10 Models - Foundation models"
SLEEVE = {"enabled": True, "slots": 2}


class FakeBook(ar.Book):
    """Enter at rank 5, exit past rank 7. A one-step rating change moves the
    total by 2 points, so OUT 3 -> 4 passes H5 and takes rank 5."""

    TOTALS = {"H1": 90, "H2": 88, "H3": 86, "H4": 84, "H5": 80,
              "OUT": 79.5, "X1": 78, "X2": 77.5, "X3": 50, "ANT": 40}

    def __init__(self, root, today=None):
        self.root, self.today = root, today or TODAY
        self.n, self.m = 5, 7
        self.held = {"H1", "H2", "H3", "H4", "H5", "ANT"}
        self.tradable = lambda t: True
        self.gate_days = 30
        self.sleeve = merged(SLEEVE)
        self.data = {t: {"ticker": t, "layer": LAB if t == "ANT" else "06 Silicon",
                         "TOTAL": float(v), "AI": 90.0 if t == "ANT" else 60.0,
                         "Growth": 72.0 if t == "ANT" else 50.0, "Tier": "✓✓"}
                     for t, v in self.TOTALS.items()}

    def rating(self, ticker, dim):
        return 3

    def with_changes(self, changes):
        new = FakeBook(self.root, self.today)
        new.__dict__.update(self.__dict__)
        new.data = {t: dict(r) for t, r in self.data.items()}
        for c in changes:
            new.data[c["ticker"]]["TOTAL"] += 2 * (c["new"] - 3)
        return new

    def scores(self):
        return self.data

    def totals(self):
        return {t: r["TOTAL"] for t, r in self.data.items()}


@pytest.fixture
def root(tmp_path, monkeypatch):
    (tmp_path / "tracking").mkdir()
    (tmp_path / "00-master").mkdir()
    (tmp_path / "tracking/rating-proposals.md").write_text("# Rating proposals\n")
    for t in FakeBook.TOTALS:
        brief(tmp_path, t, 1)
    monkeypatch.setattr(ar, "ROOT", tmp_path)
    monkeypatch.setattr(ar, "Book", FakeBook)
    monkeypatch.setattr(ar, "_write", lambda *a: None)      # no workbook here
    return tmp_path


def brief(root, ticker, days_old):
    """Leave `ticker` with exactly one briefing, `days_old` days old."""
    d = root / "per-stock" / ticker
    d.mkdir(parents=True, exist_ok=True)
    for f in d.iterdir():
        f.unlink()
    (d / f"context-{TODAY - dt.timedelta(days=days_old)}.md").write_text("x")


def hold(root, ticker, days_left):
    exp = str(TODAY + dt.timedelta(days=days_left)) if days_left is not None else None
    (root / "00-master/entry-holds.json").write_text(json.dumps(
        {ticker: {"reason": "guidance cut", "expires": exp}}))


def rate(ticker, new):
    return {"ticker": ticker, "dim": "R1", "new": new, "kind": "checked",
            "second": new, "confidence": "High", "final": True,
            "source": "10-K acc. 0001137789-26-000159", "why": "test"}


def run(*changes):
    out = ar.apply(list(changes), today=TODAY)
    return ([c["ticker"] for c in out["applied"]],
            [(c["ticker"], c["reason"]) for c in out["needs_dom"]])


def proposals(root):
    return (root / "tracking/rating-proposals.md").read_text()


# ── real effects still go to Dom ────────────────────────────────────────────

def test_a_genuine_entry_goes_to_dom(root):
    applied, dom = run(rate("OUT", 4))
    assert applied == [] and dom == [("OUT", ar.CHANGES_HOLDINGS)]
    assert "membership change: YES" in proposals(root)


def test_a_genuine_exit_clock_goes_to_dom(root):
    hold(root, "OUT", 60)                    # so the exit is the only effect
    applied, dom = run(rate("H5", 1))
    assert applied == [] and dom == [("H5", ar.CHANGES_HOLDINGS)]
    after = FakeBook(root).with_changes([rate("H5", 1)])
    assert ar.signature(after) == ((), ("H5",))


def test_a_blocked_name_does_not_hide_a_real_entry_beside_it(root):
    hold(root, "OUT", 60)
    applied, dom = run(rate("OUT", 4), rate("X1", 5))
    assert applied == ["OUT"] and dom == [("X1", ar.CHANGES_HOLDINGS)]


# ── the entry gate (rule 35) ────────────────────────────────────────────────

def test_an_entrant_on_a_hold_is_not_an_entry(root):
    hold(root, "OUT", 60)
    after = FakeBook(root).with_changes([rate("OUT", 4)])
    assert ar.signature(after) == ((), ())
    assert run(rate("OUT", 4)) == (["OUT"], [])


def test_a_stale_briefing_entrant_waits_for_dom_but_does_not_move_the_book(root):
    """Nothing asks Dom before a refreshed briefing lets the name in, so the
    rating does. It is not a holdings change today, and must not say so."""
    brief(root, "OUT", 59)
    after = FakeBook(root).with_changes([rate("OUT", 4)])
    assert ar.signature(after) == ((), ())
    applied, dom = run(rate("OUT", 4))
    assert applied == [] and dom[0][0] == "OUT"
    assert "OUT" in dom[0][1] and "59d old" in dom[0][1]
    assert "membership change: no" in proposals(root)


@pytest.mark.parametrize("days_left", [dom_inbox.HOLD_WARN_DAYS, 0, None])
def test_a_hold_dom_was_already_asked_about_is_no_backstop(root, days_left):
    hold(root, "OUT", days_left)
    applied, dom = run(rate("OUT", 4))
    assert applied == [] and dom[0][0] == "OUT"


def test_a_name_already_waiting_is_not_raised_again(root):
    brief(root, "OUT", 59)
    base = FakeBook(root).with_changes([rate("OUT", 4)])
    assert ar.effect(base, base.with_changes([rate("OUT", 4)])) == ("", False)


def test_a_waiting_name_falling_back_out_is_not_a_holdings_change(root):
    brief(root, "OUT", 59)
    base = FakeBook(root).with_changes([rate("OUT", 4)])
    assert ar.effect(base, base.with_changes([rate("OUT", 2)])) == ("", False)


def test_the_gate_switched_off_lets_the_entry_count(root, monkeypatch):
    hold(root, "OUT", 60)
    book = FakeBook(root)
    book.gate_days = None
    assert ar.signature(book.with_changes([rate("OUT", 4)])) == (("OUT",), ())


# ── the Frontier Lab Sleeve (rule 41) ───────────────────────────────────────

def test_a_sleeve_name_outside_the_top_ranks_is_held(root):
    book = FakeBook(root)
    assert ar.ranked(book).index("ANT") + 1 > book.m
    assert ar.signature(book) == ((), ())


def test_a_sleeve_name_below_its_floors_is_an_exit(root):
    book = FakeBook(root)
    after = book.with_changes([])
    after.data["ANT"]["AI"] = 79.0
    assert ar.effect(book, after) == (ar.CHANGES_HOLDINGS, True)
    assert ar.signature(after) == ((), ("ANT",))


def test_a_second_lab_reaching_the_floors_is_an_entry(root):
    book = FakeBook(root)
    after = book.with_changes([])
    after.data["X3"].update(layer=LAB, AI=88.0, Growth=75.0)
    assert ar.signature(after) == (("X3",), ())
    hold(root, "X3", 60)
    assert ar.signature(after) == ((), ())


def test_without_the_sleeve_the_same_name_exits(root):
    book = FakeBook(root)
    book.sleeve = merged({"enabled": False})
    assert ar.signature(book) == ((), ("ANT",))


# ── the same answer as refresh_targets, on the same book ────────────────────

def _targets(path, book):
    wb = openpyxl.Workbook()
    sz = wb.active
    sz.title = "Sizing Rules"
    for row in (["Cash buffer %", 0], ["Max single position %", 1.0],
                ["Portfolio Value ($)", 10000], ["Entry rank", book.n],
                ["Exit rank", book.m], ["Max positions", 20]):
        sz.append(row)
    tg = wb.create_sheet("Targets")
    tg.append(["test"])
    tg.append(["Ticker", "Layer", "TOTAL", "Tier", "Rank", "Status",
               "Include?", "Override", "Target %", "Notes"])
    for t in sorted(book.held):
        tg.append([t, "", 0, "", 0, "HOLD", "Y", None, 0, None])
    wb.save(path)


@pytest.mark.parametrize("case", ["entry", "held back", "stale", "exit",
                                  "sleeve floor", "second lab"])
def test_signature_agrees_with_refresh_targets(root, monkeypatch, case):
    book = FakeBook(root)
    if case == "held back":
        hold(root, "OUT", 60)
    if case == "stale":
        brief(root, "OUT", 59)
    after = book.with_changes([rate("H5", 1) if case == "exit" else rate("OUT", 4)])
    if case == "sleeve floor":
        after.data["ANT"]["Growth"] = 59.0
    if case == "second lab":
        after.data["X3"].update(layer=LAB, AI=88.0, Growth=75.0)

    path = root / "portfolio.xlsx"
    _targets(path, book)
    monkeypatch.setattr(rt, "_REPO_ROOT", root)
    monkeypatch.setattr(rt, "recalc", lambda: list(after.data.values()))
    monkeypatch.setattr(rt, "load_cfg", lambda: {"events": [{
        "date": "2026-01-01", "cash": 0.0, "tiers": {},
        "allocations": {t: 1.0 for t in book.held}}]})
    monkeypatch.setattr(rt, "load_pcfg", lambda: {
        "selection": {"mode": "rank", "tradable_only": True,
                      "entry_gate": True, "entry_gate_days": 30},
        "sizing": {"mode": "equal", "lookback": 60, "drift_band": 0.25},
        "shadows": {"top": 15, "next": 25, "tail": 40},
        "frontier_lab_sleeve": SLEEVE})
    rep = rt.refresh(dry_run=True, portfolio=str(path), check_freshness=False)

    entered, exiting = ar.signature(after)
    assert set(entered) == set(rep["entered"])
    assert set(exiting) == set(rep["pending"]) | set(rep["exited"])


# ── the inbox reads the book as it is now, not the line written days ago ────

def _inbox_root(root, line):
    (root / "tracking/rating-proposals.md").write_text(f"""# Rating proposals

## {TODAY} — OUT — R1 Customer Concentration 3 → 4  (confidence High)
Event: x
Why: test.
Effect if approved: Total 79.50 → 81.50, rank 6 → 5; membership change: {line}.
Status: PROPOSED
""")


def _item(root, kind="rating"):
    c = dom_inbox.collect(root, TODAY)
    return next(i for i in c["items"] if i["kind"] == kind), c


def test_inbox_drops_a_stale_yes(root):
    _inbox_root(root, "YES")
    hold(root, "OUT", 60)
    item, _ = _item(root)
    assert item["moves_membership"] is False and item["priority"] != 1


def test_inbox_raises_a_stale_no(root):
    _inbox_root(root, "no")
    item, _ = _item(root)
    assert item["moves_membership"] is True and item["priority"] == 1


def test_inbox_keeps_the_written_line_and_says_so_when_it_cannot_check(root, monkeypatch):
    _inbox_root(root, "YES")

    def broken(*_):
        raise OSError("no workbook")
    monkeypatch.setattr(ar, "Book", broken)
    item, c = _item(root)
    assert item["moves_membership"] is True and item["priority"] == 1
    assert any("portfolio effect" in p for p in c["problems"])


def test_an_expiring_hold_that_is_all_that_blocks_an_entry_is_decided_first(root, monkeypatch):
    """This is the review that lets apply_ratings apply a change to a held-back
    name, so it has to say what is at stake."""
    (root / "tracking/rating-proposals.md").write_text("# Rating proposals\n")
    hold(root, "OUT", 9)
    item, _ = _item(root, "hold")
    assert not item.get("moves_membership")          # ranks outside the line
    monkeypatch.setattr(FakeBook, "TOTALS", dict(FakeBook.TOTALS, OUT=81.5))
    item, _ = _item(root, "hold")
    assert item["moves_membership"] is True and item["priority"] == 1

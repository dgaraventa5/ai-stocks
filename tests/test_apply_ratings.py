"""Rating changes a run may make by itself (rule 37, 2026-12-14). Everything
that would change what the portfolio holds still goes to Dom."""
import datetime as dt
import json
import shutil
from pathlib import Path

import pytest
from openpyxl import load_workbook

import apply_ratings as ar

ROOT = Path(__file__).resolve().parent.parent
TODAY = dt.date(2026, 12, 19)


# ── what may be applied at all ──────────────────────────────────────────────

def checked(**over):
    return {"ticker": "NOW", "dim": "R1", "new": 4, "old": 3, "kind": "checked",
            "second": 4, "confidence": "High", "final": True,
            "source": "10-K acc. 0001137789-26-000159", "why": "band 4", **over}


def test_a_filing_backed_rating_confirmed_twice_is_allowed():
    assert ar.refusal(checked()) == ""


@pytest.mark.parametrize("over, word", [
    ({"second": 3}, "second"),
    ({"second": None}, "second"),
    ({"source": "Simply Wall St article"}, "primary"),
    ({"confidence": "Low"}, "confidence"),
    ({"final": False}, "final"),
    ({"old": 1, "new": 5, "second": 5}, "steps"),
    ({"ticker": "ANT"}, "ANT"),
    ({"new": 7, "second": 7}, "1 to 5"),
])
def test_anything_less_goes_to_dom(over, word):
    assert word in ar.refusal(checked(**over))


def test_a_calculated_rating_needs_no_second_reader():
    c = checked(kind="calculated", dim="M2", second=None, source="Yahoo prices")
    assert ar.refusal(c) == ""
    assert "calculated" in ar.refusal({**c, "dim": "D3"})


# ── applying, on a copy of the real workbook ────────────────────────────────

@pytest.fixture
def repo(tmp_path, monkeypatch):
    for rel in ("00-master/ai_supply_chain_scoring.xlsx", "00-master/portfolio.xlsx",
                "00-master/reverse-dcf.json", "tracking/portfolio-config.json"):
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / rel, tmp_path / rel)
    (tmp_path / "tracking" / "rating-proposals.md").write_text("# Rating proposals\n")
    monkeypatch.setattr(ar, "ROOT", tmp_path)
    return tmp_path


def rating(repo, ticker, dim):
    ws = load_workbook(repo / "00-master/ai_supply_chain_scoring.xlsx")["Watchlist"]
    for r in range(2, ws.max_row + 1):
        if ws.cell(r, 1).value == ticker:
            return ws.cell(r, ar.DIM_COLS[dim]).value


def audit(repo):
    ws = load_workbook(repo / "00-master/ai_supply_chain_scoring.xlsx")["Rating Audit"]
    return [c.value for c in ws[ws.max_row]]


def calc(ticker, dim, new):
    return {"ticker": ticker, "dim": dim, "new": new, "kind": "calculated",
            "source": "Yahoo prices 2026-12-18", "why": "test", "confidence": "High"}


def far_name(repo):
    """A name ranked far below the portfolio line."""
    return ar.ranked(ar.Book(repo))[120]


def test_a_change_is_written_with_its_audit_row_and_log(repo):
    t = far_name(repo)
    old = rating(repo, t, "M2")
    new = 1 if old != 1 else 2
    out = ar.apply([calc(t, "M2", new)], today=TODAY)
    assert [c["ticker"] for c in out["applied"]] == [t]
    assert rating(repo, t, "M2") == new
    row = audit(repo)
    assert row[:4] == ["2026-12-19", t, "M2", new] and row[7] == ar.AUTO_TYPE
    log = (repo / "tracking/rating-changes.jsonl").read_text().splitlines()
    assert json.loads(log[-1])["id"] == f"2026-12-19:{t}:M2"


def test_an_unchanged_rating_writes_nothing(repo):
    t = far_name(repo)
    before = audit(repo)
    out = ar.apply([calc(t, "M2", rating(repo, t, "M2"))], today=TODAY)
    assert out["applied"] == [] and audit(repo) == before


def test_a_change_that_would_move_the_portfolio_is_proposed_not_applied(repo):
    book = ar.Book(repo)
    held = [t for t in ar.ranked(book) if t in book.held][-1]
    # push the weakest holding's momentum, thesis and risk to the floor
    changes = [calc(held, d, 1) for d in ("M1", "M2", "M3")]
    for c in changes:
        c["old"] = book.rating(c["ticker"], c["dim"])
    assert ar.signature(book) != ar.signature(book.with_changes(
        changes + [{"ticker": held, "dim": d, "new": 1} for d in
                   ("D1", "D2", "D3", "D4", "D5", "R1", "R2", "R3", "R4")]))
    other = far_name(repo)
    new = 1 if book.rating(other, "M2") != 1 else 2
    big = [{**calc(held, d, 1), "kind": "test"} for d in ar.DIM_COLS]
    out = ar.apply(big + [calc(other, "M2", new)], today=TODAY, check=lambda c: "")
    assert out["needs_dom"], "nothing was held back"
    assert ar.signature(ar.Book(repo)) == ar.signature(book)
    assert rating(repo, other, "M2") == new          # the rest still goes through
    text = (repo / "tracking/rating-proposals.md").read_text()
    assert "membership change: YES" in text and "Status: PROPOSED" in text


def test_a_refused_change_becomes_one_proposal_not_two(repo):
    t = far_name(repo)
    c = checked(ticker=t, second=None)
    c["new"] = 1 if rating(repo, t, "R1") != 1 else 2
    ar.apply([c], today=TODAY)
    ar.apply([c], today=TODAY)
    text = (repo / "tracking/rating-proposals.md").read_text()
    assert text.count(f"— {t} — R1") == 1
    assert "Why: band 4. Left for Dom because the second reader" in text


def test_undo_restores_the_rating_and_keeps_it_there(repo):
    t = far_name(repo)
    old = rating(repo, t, "M2")
    new = 1 if old != 1 else 2
    ar.apply([calc(t, "M2", new)], today=TODAY)
    ar.undo(f"2026-12-19:{t}:M2", "Dom disagrees", today=TODAY)
    assert rating(repo, t, "M2") == old
    assert audit(repo)[7] == "Override"
    out = ar.apply([calc(t, "M2", new)], today=TODAY + dt.timedelta(days=7))
    assert out["applied"] == [] and rating(repo, t, "M2") == old
    later = TODAY + dt.timedelta(days=ar.UNDO_HOLDS_DAYS + 1)
    assert ar.apply([calc(t, "M2", new)], today=later)["applied"]


def test_recent_lists_only_this_weeks_standing_changes(repo):
    t = far_name(repo)
    new = 1 if rating(repo, t, "M2") != 1 else 2
    ar.apply([calc(t, "M2", new)], today=TODAY)
    assert [c["ticker"] for c in ar.recent(7, TODAY)] == [t]
    assert ar.recent(7, TODAY + dt.timedelta(days=9)) == []
    ar.undo(f"2026-12-19:{t}:M2", "no", today=TODAY)
    assert ar.recent(7, TODAY) == []


def test_score_selection_mode_fails_closed(repo):
    cfg = json.loads((repo / "tracking/portfolio-config.json").read_text())
    cfg["selection"]["mode"] = "score"
    (repo / "tracking/portfolio-config.json").write_text(json.dumps(cfg))
    with pytest.raises(SystemExit):
        ar.apply([calc("NOW", "M2", 1)], today=TODAY)


@pytest.mark.parametrize("word", ["High", "Med", "Medium", "Medium-High"])
def test_every_spelling_of_medium_or_better_counts(word):
    assert ar.refusal(checked(confidence=word)) == ""

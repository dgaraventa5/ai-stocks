"""Momentum ratings are measured, not proposed (rule 37, 2026-12-14). Expected
values follow ratings Dom approved by hand."""
import datetime as dt

import pytest

import momentum_ratings as mr

TODAY = dt.date(2026, 12, 14)


# ── M1: are analysts raising or cutting? ────────────────────────────────────

@pytest.mark.parametrize("chg, up, down, want", [
    (6.5, 41, 4, 5),        # NVDA 2026-12
    (3.7, 18, 5, 5),        # APP 2026-12
    (-4.4, 2, 6, 2),        # RDDT 2026-12
    (1.8, 5, 3, 4),         # some up, few down
    (0.3, 6, 5, 3),         # stable
    (-14.0, 0, 7, 1),       # multiple cuts, sharply lower
    (-14.0, 0, 0, 2),       # cut two months ago, nothing since
    (0.0, 0, 5, 2),         # cuts arriving before the average moves
    (18.1, 1, 4, 3),        # MU 2026-12: up sharply, then a few trims: mixed
    (-18.7, 3, 1, 2),       # WULF 2026-12: the average fell whatever the count
    (9.0, 1, 0, 4),         # one analyst is not "multiple upward revisions"
])
def test_m1_bands(chg, up, down, want):
    assert mr.m1_band(chg, up, down) == want


def est(cur, old, up=5, down=0, analysts=10):
    return {"current": cur, "old": old, "up": up, "down": down, "analysts": analysts}


def test_m1_skips_what_it_cannot_measure():
    assert mr.rate_m1("AAA", est(2.0, 1.9, analysts=2), 3)[0] is None
    assert mr.rate_m1("AAA", est(0.02, 0.01), 3)[0] is None
    assert mr.rate_m1("EQIX", est(20.0, 15.0), 3)[0] is None    # REITs report FFO


def test_m1_a_smaller_loss_is_an_upgrade():
    assert mr.rate_m1("AAA", est(-0.40, -0.50), 3)[0] == 5


# ── M2: price against its sector over six months ────────────────────────────

@pytest.mark.parametrize("gap, want", [
    (25, 5), (12, 4), (0, 3), (-12, 2), (-25, 1)])
def test_m2_bands(gap, want):
    assert mr.m2_band(gap) == want


@pytest.mark.parametrize("gap, old, want", [
    (20.5, 4, 4),       # just over the line: not yet
    (22.5, 4, 5),
    (19.0, 5, 5),       # just under: keeps it
    (17.5, 5, 4),
    (-30, 5, 1),        # a real collapse is not slowed down
])
def test_m2_does_not_flip_on_a_hairline(gap, old, want):
    assert mr.settle(mr.m2_band, gap, 2.0, old) == want


def test_every_tradable_name_has_a_sector_benchmark():
    for layer, ticker, want in [
            ("06 — Silicon", "NVDA", "SMH"), ("10 — Models, Software", "NOW", "IGV"),
            ("01 — Power", "CEG", "XLU"), ("01 — Power", "BE", "XLI"),
            ("11 — Robotics", "ISRG", "IHI"), ("09 — Cloud", "MSFT", "SPY")]:
        assert mr.benchmark(ticker, layer) == want


def test_the_six_month_gap_uses_shared_trading_days():
    days = [dt.date(2026, 1, 1) + dt.timedelta(days=i) for i in range(140)]
    flat = {d: 100.0 for d in days}
    up = {d: 100.0 + i for i, d in enumerate(days)}
    gap = mr.six_month_gap(up, flat)
    assert gap == pytest.approx((up[days[-1]] / up[days[-127]] - 1) * 100)
    short = {d: 1.0 for d in days[:80]}
    assert mr.six_month_gap(short, flat) is None


# ── M2 IPO floor and the frontier-lab bypass (rule 40, 2026-12-24) ───────────

def _path(n, start=100.0, step=1.0, origin=None):
    origin = origin or dt.date(2026, 11, 19)
    days = [origin + dt.timedelta(days=i) for i in range(n)]
    return {d: start + i * step for i, d in enumerate(days)}


def test_a_recent_ipo_without_the_bypass_still_needs_six_months():
    stock, fund = _path(25, step=2.0), _path(25, step=0.2)
    gap, why = mr.m2_gap(stock, fund, "NEWIPO")
    assert gap is None and why == "under six months of prices"
    assert mr.six_month_gap(stock, fund) is None


def test_bypass_ticker_uses_day1_through_latest_vs_the_sector_fund():
    stock, fund = _path(25, start=97.17, step=2.5), _path(25, start=96.10, step=0.35)
    gap, window = mr.m2_gap(stock, fund, "ANT")
    days = sorted(stock)
    want = (stock[days[-1]] / stock[days[0]] - fund[days[-1]] / fund[days[0]]) * 100
    assert window == "25 post-IPO trading days"
    assert gap == pytest.approx(want)
    assert mr.m2_band(gap) == 5


def test_bypass_ticker_under_the_ten_day_floor_stays_unmeasured():
    stock, fund = _path(9, step=2.0), _path(9, step=0.2)
    gap, why = mr.m2_gap(stock, fund, "ANT")
    assert gap is None and "10" in why


def test_bypass_ticker_with_a_full_window_still_uses_six_months():
    stock, fund = _path(140, step=1.0), _path(140, step=0.0)
    gap, window = mr.m2_gap(stock, fund, "ANT")
    assert window == "six months"
    assert gap == pytest.approx(mr.six_month_gap(stock, fund))


def test_openai_is_documented_but_not_on_the_bypass_set_until_it_lists():
    from momentum_bypass import MOMENTUM_BYPASS_TICKERS
    assert "ANT" in MOMENTUM_BYPASS_TICKERS
    assert "OPENAI" not in MOMENTUM_BYPASS_TICKERS


def test_conflicted_ant_is_still_skipped_by_an_automated_momentum_run(monkeypatch):
    seen = []

    class Book:
        index = {"ANT": {}, "NOW": {}}
        def tradable(self, t):
            return True
        def rating(self, t, d):
            return 3

    class Sheet:
        def iter_rows(self, **kw):
            return [("ANT", "Anthropic", "10 Models"),
                    ("NOW", "ServiceNow", "10 Models")]

    class WB:
        def __getitem__(self, name):
            return Sheet()

    monkeypatch.setattr(mr, "measure", lambda names, rating, today: seen.extend(names) or [])
    monkeypatch.setattr(mr, "usable", lambda readings: [])
    import apply_ratings as ar
    monkeypatch.setattr(ar, "Book", lambda root: Book())
    monkeypatch.setattr(ar, "apply", lambda *a, **k: {"applied": [], "needs_dom": []})
    monkeypatch.setattr(ar, "report", lambda out: "applied 0")
    import openpyxl
    monkeypatch.setattr(openpyxl, "load_workbook", lambda *a, **k: WB())
    mr.main(["--dry-run"])
    assert [t for t, _ in seen] == ["NOW"]
    assert "ANT" in ar.CONFLICTED


# ── M3: has an insider bought? ──────────────────────────────────────────────

def buy(who, value, days_ago=30, position="Director"):
    return {"who": who, "value": value, "position": position,
            "date": TODAY - dt.timedelta(days=days_ago)}


@pytest.mark.parametrize("buys, old, want", [
    ([buy("A", 9e3), buy("B", 9e3)], 3, 5),          # size never downgrades two
    ([buy("A", 9e4), buy("A", 9e4)], 3, 4),          # one person, twice
    ([buy("A", 2e6)], 3, 5),                         # a lone buy over $1M
    ([], 5, 3),                                      # the old buys aged out
    ([buy("A", 9e4, 400)], 4, 3),
    ([], 3, 3),
    ([], 2, 2),                                      # selling is judged by research
    ([buy("A", 9e6, position="Beneficial Owner of more than 10%")], 3, 3),
])
def test_m3(buys, old, want):
    assert mr.m3_band(buys, old, TODAY) == want


# ── the run ─────────────────────────────────────────────────────────────────

def test_a_run_that_could_not_look_changes_nothing():
    readings = [{"ticker": f"T{i}", "dim": "M2", "new": None, "error": i < 4}
                for i in range(10)]
    with pytest.raises(SystemExit, match="could not look"):
        mr.usable(readings)
    assert mr.usable([{"ticker": "A", "dim": "M2", "new": 4, "error": False}])


def test_empty_estimates_count_as_a_failed_lookup(monkeypatch):
    import sys
    import types

    class Empty:
        def __getattr__(self, name):
            raise KeyError("+1y")

    monkeypatch.setitem(sys.modules, "yfinance",
                        types.SimpleNamespace(Ticker=lambda t: Empty()))
    monkeypatch.setattr(mr.time, "sleep", lambda s: None)
    m1 = mr.measure([("NVDA", "06")], lambda t, d: 3, TODAY)[0]
    assert m1["dim"] == "M1" and m1["error"]

#!/usr/bin/env python3
"""Measure the three momentum ratings (M1-M3) and apply them (CLAUDE.md rule
37, 2026-12-14).

They are measurements, and 60 of the first 103 rating proposals Dom was asked
to approve were these three. The rubric's bands are unchanged; this only fixes
how each is measured, so every name is read the same way every week.

  M1  Yahoo consensus EPS for next fiscal year: 90-day change, plus the count
      of analysts raising and cutting in the last 30 days
  M2  126-trading-day total return minus the sector fund's
  M3  open-market buys by officers and directors in the last 365 days (Yahoo's
      Form 4 feed). Never below 3 unless research put it there: judging
      whether selling is discretionary takes a reader.

M1 and M2 only move once a reading is clearly past the line, so a name sitting
on it does not flip every week. Anything unmeasurable keeps its rating.

Recent IPOs stay unmeasured (M2 default 3) until they have WINDOW+1 shared
trading days. Tickers in momentum_bypass.MOMENTUM_BYPASS_TICKERS (ANT now;
OpenAI once it lists) instead use Day-1 close through the latest close vs
the sector ETF, once they have MIN_BYPASS_DAYS sessions. Automated runs
still skip apply_ratings.CONFLICTED (ANT).

  momentum_ratings.py                 every tradable name, apply
  momentum_ratings.py NVDA NOW        a subset
  momentum_ratings.py --dry-run       print only

Then run `recalc_watchlist.py --sync`.
"""
from __future__ import annotations

import argparse
import datetime as dt
import sys
import time

from momentum_bypass import MIN_BYPASS_DAYS, MOMENTUM_BYPASS_TICKERS

M1_MARGIN = 0.5      # percentage points past a line before M1 moves
M2_MARGIN = 2.0      # same for M2
WINDOW = 126         # trading days in six months
MIN_ANALYSTS = 3
MIN_EPS = 0.10       # below this a one-cent change is a huge percentage
REITS = {"DLR", "EQIX", "IRM"}   # analysts forecast FFO; Yahoo's EPS misreads them
# Rated on a premium private placement, which is not an open-market buy
# (rubric M3 precedent, Dom 2026-08-02).
M3_PRECEDENTS = {"SSII"}
FEED_LIMIT = 150     # rows Yahoo returns; a busy name's may not reach back a year

# Sector fund per layer, with the exceptions already used in the Rating Audit.
LAYER_BENCHMARK = {"01": "XLU", "02": "XLI", "03": "XLI", "04": "SMH", "05": "SMH",
                   "06": "SMH", "07": "SMH", "08": "SMH", "09": "SMH", "10": "IGV",
                   "11": "XLI"}
TICKER_BENCHMARK = {
    **dict.fromkeys(("BE", "BWXT", "PLUG", "CMI", "GNRC", "PSIX", "BW", "KN", "FLEX"), "XLI"),
    **dict.fromkeys(("EQT", "AR", "RRC", "EXE", "CCJ", "LEU", "UEC", "OKLO", "SMR",
                     "NNE"), "XLE"),
    **dict.fromkeys(("DLR", "EQIX", "IRM"), "XLRE"),
    **dict.fromkeys(("GOOGL", "META", "RDDT"), "XLC"),
    **dict.fromkeys(("AMZN", "TSLA"), "QQQ"),
    **dict.fromkeys(("ISRG", "PRCT", "GMED", "SSII"), "IHI"),
    "MSFT": "SPY", "AAPL": "XLK", "ORCL": "IGV", "NTAP": "IGV", "ZS": "IGV",
}


def benchmark(ticker: str, layer: str) -> str:
    return TICKER_BENCHMARK.get(ticker) or LAYER_BENCHMARK[str(layer)[:2]]


def settle(band, value: float, margin: float, old: int | None) -> int:
    """The band for `value`, moving off `old` only as far as a reading
    `margin` short of `value` would."""
    new = band(value)
    if old is None or new == old:
        return new
    return max(old, band(value - margin)) if new > old else min(old, band(value + margin))


def m1_band(chg: float, up: int, down: int) -> int:
    net = (up - down) / (up + down) if up + down else 0.0
    if chg >= 3 and up >= 2 and net >= 0.5:
        return 5
    if chg <= -10 and down >= 2 and net <= -0.5:
        return 1
    if chg >= 1 and net >= 0:
        return 4
    if chg <= -10 or (chg <= -1 and net <= 0):
        return 2
    if chg < 3 and net <= -0.6 and down >= 3:      # cuts the average has yet to show
        return 2
    return 3


def rate_m1(ticker: str, e: dict, old: int | None) -> tuple[int | None, str]:
    if ticker in REITS:
        return None, "REIT: analysts forecast FFO, not EPS"
    if e["analysts"] < MIN_ANALYSTS:
        return None, f"only {e['analysts']} analysts"
    if abs(e["old"]) < MIN_EPS:
        return None, "EPS too close to zero to compare"
    chg = (e["current"] - e["old"]) / abs(e["old"]) * 100
    new = settle(lambda c: m1_band(c, e["up"], e["down"]), chg, M1_MARGIN, old)
    return new, (f"Next-year EPS consensus {chg:+.1f}% in 90 days; "
                 f"{e['up']} up, {e['down']} down in 30 days")


def m2_band(gap: float) -> int:
    return 5 if gap > 20 else 4 if gap > 5 else 3 if gap >= -5 else 2 if gap >= -20 else 1


def six_month_gap(stock: dict, fund: dict) -> float | None:
    """Return over the last WINDOW shared trading days, stock minus fund, in
    points. None without a full window."""
    days = sorted(set(stock) & set(fund))
    if len(days) <= WINDOW:
        return None
    a, b = days[-WINDOW - 1], days[-1]
    return (stock[b] / stock[a] - fund[b] / fund[a]) * 100


def post_ipo_gap(stock: dict, fund: dict) -> float | None:
    """Day-1 close through latest close, stock minus fund, in points.
    None with fewer than MIN_BYPASS_DAYS shared sessions."""
    days = sorted(set(stock) & set(fund))
    if len(days) < MIN_BYPASS_DAYS:
        return None
    a, b = days[0], days[-1]
    return (stock[b] / stock[a] - fund[b] / fund[a]) * 100


def m2_gap(stock: dict, fund: dict, ticker: str) -> tuple[float | None, str]:
    """(gap, window label) for M2. Full six-month window when it exists;
    bypass tickers with a shorter post-IPO history use Day-1 through latest."""
    gap = six_month_gap(stock, fund)
    if gap is not None:
        return gap, "six months"
    if ticker in MOMENTUM_BYPASS_TICKERS:
        gap = post_ipo_gap(stock, fund)
        if gap is None:
            return None, f"under {MIN_BYPASS_DAYS} post-IPO trading days"
        n = len(set(stock) & set(fund))
        return gap, f"{n} post-IPO trading days"
    return None, "under six months of prices"


def m3_band(buys: list[dict], old: int | None, today: dt.date) -> int:
    live = [b for b in buys if (today - b["date"]).days <= 365
            and "beneficial owner" not in str(b["position"]).lower()]
    if len({b["who"] for b in live}) >= 2:
        return 5
    if live:
        return 5 if max(b["value"] for b in live) > 1e6 else 4
    return min(old, 3) if old else 3


def usable(readings: list[dict], limit: float = 0.2) -> list[dict]:
    """The readings worth applying. A run where many lookups failed could not
    look, which must not read as 'nothing changed'."""
    failed = [r for r in readings if r["error"]]
    if len(failed) > limit * len(readings):
        raise SystemExit(f"could not look: {len(failed)} of {len(readings)} lookups "
                         "failed; nothing applied")
    return [r for r in readings if r["new"] is not None]


# ── Yahoo ───────────────────────────────────────────────────────────────────

def _closes(ticker: str) -> dict:
    import yfinance as yf
    s = yf.Ticker(ticker).history(period="1y", auto_adjust=True)["Close"].dropna()
    return {ts.date(): float(v) for ts, v in s.items()}


def _estimates(tk) -> dict:
    t, r = tk.eps_trend.loc["+1y"], tk.eps_revisions.loc["+1y"]
    n = tk.earnings_estimate.loc["+1y", "numberOfAnalysts"]
    num = lambda v: 0 if v != v else int(v)          # NaN: no revisions
    return {"current": float(t["current"]), "old": float(t["90daysAgo"]),
            "up": num(r["upLast30days"]), "down": num(r["downLast30days"]),
            "analysts": num(n)}


def _buys(tk, today: dt.date) -> tuple[list[dict], bool]:
    """(open-market buys, whether the feed reaches back a full year)."""
    d = tk.insider_transactions
    if d is None or d.empty:
        return [], False
    dates = [x.date() for x in d["Start Date"]]
    full = len(d) < FEED_LIMIT or (today - min(dates)).days >= 365
    return [{"who": r["Insider"], "value": float(r["Value"] or 0),
             "position": r["Position"], "date": r["Start Date"].date()}
            for _, r in d.iterrows()
            if str(r["Text"]).startswith("Purchase at price")], full


def measure(names: list[tuple[str, str]], rating, today: dt.date) -> list[dict]:
    import yfinance as yf
    funds: dict[str, dict] = {}
    out = []

    def add(ticker, dim, fn, source):
        old = rating(ticker, dim)
        for attempt in (1, 2):
            try:
                new, why = fn(old)
                if new != new:                        # NaN estimate
                    new = None
                out.append({"ticker": ticker, "dim": dim, "old": old, "new": new,
                            "why": why, "source": source, "error": False})
                return
            except Exception as e:                    # noqa: BLE001 — counted in usable()
                if attempt == 2:
                    out.append({"ticker": ticker, "dim": dim, "old": old, "new": None,
                                "why": f"{type(e).__name__}: {e}"[:90],
                                "source": source, "error": True})
                time.sleep(2)

    for ticker, layer in names:
        tk = yf.Ticker(ticker)

        def m1(old):
            e = _estimates(tk)          # an empty table raises: a failed lookup
            if e["current"] != e["current"] or e["old"] != e["old"]:
                return None, "no 90-day estimate history on Yahoo"
            return rate_m1(ticker, e, old)

        def m2(old):
            fund = benchmark(ticker, layer)
            if fund not in funds:
                funds[fund] = _closes(fund)
            gap, window = m2_gap(_closes(ticker), funds[fund], ticker)
            if gap is None:
                return None, window
            return settle(m2_band, gap, M2_MARGIN, old), f"{gap:+.1f} points vs {fund} over {window}"

        def m3(old):
            if ticker in M3_PRECEDENTS:
                return None, "rated on a private placement (rubric precedent)"
            buys, full = _buys(tk, today)
            new = m3_band(buys, old, today)
            who = {b["who"] for b in buys if (today - b["date"]).days <= 365}
            if not full and (old is None or new <= old):
                return None, "insider feed does not reach back a year"
            return new, f"{len(who)} insider(s) bought on the open market in 12 months"

        add(ticker, "M1", m1, f"Yahoo analyst estimates, {today}")
        add(ticker, "M2", m2, f"Yahoo adjusted closes, {today}")
        add(ticker, "M3", m3, f"Yahoo insider transactions (Form 4), {today}")
        time.sleep(0.2)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("tickers", nargs="*")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    import apply_ratings as ar
    from openpyxl import load_workbook
    today = dt.date.today()
    book = ar.Book(ar.ROOT)
    ws = load_workbook(ar.ROOT / ar.BOOK_REL, read_only=True)["Watchlist"]
    want = {t.upper() for t in a.tickers}
    names = [(r[0], r[2]) for r in ws.iter_rows(min_row=2, max_col=3, values_only=True)
             if r[0] in book.index and book.tradable(r[0])
             and r[0] not in ar.CONFLICTED and (not want or r[0] in want)]
    readings = measure(names, book.rating, today)
    good = usable(readings)
    out = ar.apply([{**r, "kind": "calculated", "confidence": "High"} for r in good],
                   today=today, dry_run=a.dry_run)
    print(ar.report(out))
    skipped = [r for r in readings if r["new"] is None]
    print(f"measured {len(good)} of {len(readings)}; kept as is:")
    for r in skipped:
        print(f"  {r['ticker']:<6}{r['dim']} {r['why']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

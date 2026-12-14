"""Tests for scripts/fcf_source.py — one FCF calculation for FCF yield, FCF
margin and EV/FCF. Offline, stdlib only. Figures in $M from Yahoo statements
seen 2026-11-20."""
import datetime as dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import fcf_source as fs  # noqa: E402

D = dt.date
NAN = float("nan")
Q4 = [D(2026, 9, 30), D(2026, 6, 30), D(2026, 3, 31), D(2025, 12, 31)]


def test_four_consecutive_quarters_sum():
    q = {fs.OCF: dict(zip(Q4, [100, 90, 80, 70])),
         "Capital Expenditure": dict(zip(Q4, [-10, -10, -10, -10]))}
    v, note = fs.fcf_from_statements(q, {})
    assert v == 300 and note.startswith("quarterly TTM")


def test_a_gap_in_quarters_does_not_mix_years():
    # DLR: Q2 OCF blank; the old code summed four non-consecutive quarters
    q = {fs.OCF: {D(2026, 9, 30): 382, D(2026, 6, 30): NAN, D(2026, 3, 31): 532,
                  D(2025, 12, 31): 719, D(2025, 9, 30): 653},
         "Capital Expenditure": dict(zip(Q4, [-1, -1, -1, -1]))}
    a = {fs.OCF: {D(2025, 12, 31): 2412},
         "Purchase Of Investment Properties": {D(2025, 12, 31): -3181}}
    v, note = fs.fcf_from_statements(q, a)
    assert v == 2412 - 3181 and note.startswith("ANNUAL fiscal year 2025-12-31")
    assert "Purchase Of Investment Properties" in note


def test_missing_quarterly_capex_falls_to_annual():
    # APP: quarterly statement has OCF but no capex row
    q = {fs.OCF: dict(zip(Q4, [1429, 869, 1291, 1314]))}
    a = {fs.OCF: {D(2025, 12, 31): 3971}, "Capital Expenditure": {D(2025, 12, 31): -28}}
    v, note = fs.fcf_from_statements(q, a)
    assert v == 3943 and "ANNUAL" in note


def test_no_quarterly_statement_uses_latest_annual():
    # Japanese filers (6861.T) publish no quarterly cash flow on Yahoo
    a = {fs.OCF: {D(2026, 3, 31): 430680, D(2025, 3, 31): 409522},
         "Capital Expenditure": {D(2026, 3, 31): -28371, D(2025, 3, 31): -14342}}
    v, note = fs.fcf_from_statements({}, a)
    assert v == 430680 - 28371 and "2026-03-31" in note


def test_purchase_of_ppe_used_when_capital_expenditure_row_absent():
    q = {fs.OCF: dict(zip(Q4, [10, 10, 10, 10])),
         "Purchase Of PPE": dict(zip(Q4, [-2, -2, -2, -2]))}
    v, note = fs.fcf_from_statements(q, {})
    assert v == 32 and "Purchase Of PPE" in note


def test_nothing_usable_returns_none_with_reason():
    v, note = fs.fcf_from_statements({fs.OCF: {D(2025, 3, 31): -35}}, {})
    assert v is None and "no statement FCF" in note


def test_annual_year_without_capex_is_skipped_for_an_older_complete_year():
    a = {fs.OCF: {D(2025, 12, 31): 500, D(2024, 12, 31): 400},
         "Capital Expenditure": {D(2024, 12, 31): -100}}
    v, note = fs.fcf_from_statements({}, a)
    assert v == 300 and "2024-12-31" in note


# --- revenue over the FCF's own period (2026-12-02, Dom via inbox) ---------
# NVDA 2026-11-30: Yahoo's cash flow ended at the July quarter while
# info.totalRevenue already included October, printing a 35.1% FCF margin
# that is ~41% on matching quarters.

REV = "Total Revenue"


def test_revenue_sums_the_same_four_quarters_as_the_fcf():
    q = {REV: {D(2026, 12, 31): 999, **dict(zip(Q4, [40, 30, 20, 10]))}}
    v, note = fs.revenue_for_period(q, {}, D(2026, 9, 30), fs.QUARTERLY)
    assert v == 100 and "2026-09-30" in note


def test_revenue_none_when_a_matching_quarter_is_blank():
    q = {REV: {D(2026, 9, 30): 40, D(2026, 6, 30): NAN, D(2026, 3, 31): 20,
               D(2025, 12, 31): 10}}
    v, note = fs.revenue_for_period(q, {}, D(2026, 9, 30), fs.QUARTERLY)
    assert v is None and "no revenue" in note


def test_revenue_for_an_annual_fcf_uses_that_fiscal_year():
    a = {REV: {D(2025, 12, 31): 500, D(2024, 12, 31): 400}}
    v, _ = fs.revenue_for_period({}, a, D(2025, 12, 31), fs.ANNUAL)
    assert v == 500


def test_revenue_none_without_a_period():
    v, _ = fs.revenue_for_period({REV: {}}, {}, None, None)
    assert v is None


def test_revenue_allows_a_few_days_of_date_drift():
    # 52/53-week filers: the income statement column can sit a day or two
    # off the cash-flow column for the same quarter
    q = {REV: {D(2026, 9, 28): 40, D(2026, 6, 29): 30, D(2026, 3, 30): 20,
               D(2025, 12, 29): 10}}
    v, _ = fs.revenue_for_period(q, {}, D(2026, 9, 30), fs.QUARTERLY)
    assert v == 100


# --- Yahoo stopped serving "Total Revenue" (2026-12-13) --------------------
# Every ticker lost the row, so the period match above fell back to the TTM
# figure and AVGO's FCF margin printed 36.99% instead of 44.2%.

OPREV = "Operating Revenue"


def test_revenue_falls_back_to_operating_revenue_and_says_so():
    q = {OPREV: dict(zip(Q4, [40, 30, 20, 10]))}
    v, note = fs.revenue_for_period(q, {}, D(2026, 9, 30), fs.QUARTERLY)
    assert v == 100 and OPREV in note


def test_total_revenue_is_preferred_and_rows_are_never_mixed():
    q = {REV: dict(zip(Q4, [40, 30, 20, 10])),
         OPREV: dict(zip(Q4, [44, 33, 22, 11]))}
    v, note = fs.revenue_for_period(q, {}, D(2026, 9, 30), fs.QUARTERLY)
    assert v == 100 and OPREV not in note
    q[REV].pop(Q4[3])                       # incomplete: use the other row whole
    assert fs.revenue_for_period(q, {}, D(2026, 9, 30), fs.QUARTERLY)[0] == 110


def test_annual_revenue_falls_back_too():
    a = {OPREV: {D(2025, 12, 31): 500}}
    assert fs.revenue_for_period({}, a, D(2025, 12, 31), fs.ANNUAL)[0] == 500


def test_revenue_row_picks_the_first_row_with_data():
    assert fs.revenue_row({OPREV: {D(2025, 12, 31): 5}})[0] == OPREV
    assert fs.revenue_row({REV: {D(2025, 12, 31): NAN},
                           OPREV: {D(2025, 12, 31): 5}})[0] == OPREV
    assert fs.revenue_row({REV: {D(2025, 12, 31): 6},
                           OPREV: {D(2025, 12, 31): 5}})[0] == REV
    assert fs.revenue_row({}) == (None, {})

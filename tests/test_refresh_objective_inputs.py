import json
import datetime as dt
from pathlib import Path
from openpyxl import Workbook, load_workbook
import scripts.refresh_objective_inputs as roi


def _make_scoring(tmp_path):
    wb = Workbook()
    ws = wb.active
    ws.title = "Watchlist"
    headers = ["Ticker", "Company", "Layer", "Last Updated", "Fwd P/E"]
    ws.append(headers)
    for t in ["NVDA", "TSM", "MU", "GEV"]:
        ws.append([t, f"{t} Inc", "06 Silicon", None, None])
    p = tmp_path / "scoring.xlsx"
    wb.save(p)
    return p


def _make_portfolio(tmp_path):
    wb = Workbook()
    ws = wb.active
    ws.title = "Targets"
    ws.append(["Target Portfolio", None, None, None, None, None])
    ws.append(["Ticker", "Layer", "TOTAL", "Tier", "Rank", "Status"])
    ws.append(["NVDA", "06", 84.0, "✓✓", 1, "HOLD"])
    ws.append(["MU", "06", 79.9, "✓✓", 2, "HOLD"])
    ws.append(["XYZ", "06", 70.0, "✓✓", 3, None])  # not HOLD
    p = tmp_path / "portfolio.xlsx"
    wb.save(p)
    return p


def test_resolve_portfolio_returns_hold_tickers(tmp_path):
    sp = _make_scoring(tmp_path)
    pp = _make_portfolio(tmp_path)
    assert roi.resolve_targets("portfolio", scoring_path=sp, portfolio_path=pp) == ["NVDA", "MU"]


def test_resolve_all_returns_every_watchlist_ticker(tmp_path):
    sp = _make_scoring(tmp_path)
    pp = _make_portfolio(tmp_path)
    assert roi.resolve_targets("all", scoring_path=sp, portfolio_path=pp) == ["NVDA", "TSM", "MU", "GEV"]


def test_resolve_subset_drops_unknowns(tmp_path):
    sp = _make_scoring(tmp_path)
    pp = _make_portfolio(tmp_path)
    assert roi.resolve_targets(["nvda", "ZZZZ"], scoring_path=sp, portfolio_path=pp) == ["NVDA"]


L9 = "09 Compute-as-a-Service / Neocloud GPU clouds"
TODAY = dt.date(2026, 6, 24)


def _cap(tmp_path, payload):
    p = tmp_path / "capacity-mw.json"
    p.write_text(json.dumps(payload))
    return p


def test_mw_flag_missing_entry(tmp_path):
    cj = _cap(tmp_path, {})
    f = roi.mw_staleness_flag("CRWV", L9, TODAY, capacity_json=cj)
    assert f is not None and "EV/MW" in f and "missing" in f.lower()


def test_mw_flag_stale_asof(tmp_path):
    # Real capacity-mw.json uses the key "asof" (no underscore) — see _meta/CRWV.
    cj = _cap(tmp_path, {"CRWV": {"secured_gross_mw": 300, "asof": "2026-03-01"}})
    f = roi.mw_staleness_flag("CRWV", L9, TODAY, capacity_json=cj)
    assert f is not None and "EV/MW" in f and "days old" in f.lower()


def test_mw_flag_fresh_returns_none(tmp_path):
    cj = _cap(tmp_path, {"CRWV": {"secured_gross_mw": 300, "asof": "2026-06-01"}})
    assert roi.mw_staleness_flag("CRWV", L9, TODAY, capacity_json=cj) is None


def test_mw_flag_non_l9_returns_none(tmp_path):
    cj = _cap(tmp_path, {})
    assert roi.mw_staleness_flag("NVDA", "06 Silicon", TODAY, capacity_json=cj) is None


# ---------------------------------------------------------------------------
# Task 3: apply_guards tests
# ---------------------------------------------------------------------------

def _blank_existing():
    return {k: None for k in roi.OBJ_COLS}


def test_guard_currency_mapped_writes_fixed_ratios():
    # Real ADR trap (USD trading / TWD financials) where compute_inputs already
    # sourced the 3 ratios from the local listing -> written through, NOT blanked.
    info = {"currency": "USD", "financialCurrency": "TWD"}
    fresh = {"fwd_pe": 23.4, "ev_ebitda": 22.0, "fcf_yield": 1.64, "ps": 15.6,
             "roic": 20.0, "gross_mgn": 55.0, "fcf_mgn": 30.0, "nd_ebitda": 0.5,
             "rev_3y_cagr": 25.0, "rev_yoy": 30.0, "eps_yoy": 40.0}
    writes, flags = roi.apply_guards(info, fresh, _blank_existing())
    assert writes["ev_ebitda"] == 22.0 and writes["ps"] == 15.6 and writes["fcf_yield"] == 1.64
    assert writes["fwd_pe"] == 23.4
    assert any("foreign" in f.lower() or "local" in f.lower() for f in flags)


def test_guard_currency_unmapped_blanks():
    # Real ADR trap with no local mapping -> compute_inputs left the 3 as None
    # -> apply_guards writes them blank.
    info = {"currency": "USD", "financialCurrency": "TWD"}
    fresh = {"fwd_pe": 23.4, "ev_ebitda": None, "fcf_yield": None, "ps": None,
             "roic": 20.0, "gross_mgn": 55.0, "fcf_mgn": 30.0, "nd_ebitda": 0.5,
             "rev_3y_cagr": 25.0, "rev_yoy": 30.0, "eps_yoy": 40.0}
    writes, flags = roi.apply_guards(info, fresh, _blank_existing())
    assert writes["ps"] is None and writes["ev_ebitda"] is None and writes["fcf_yield"] is None
    assert writes["fwd_pe"] == 23.4
    assert any("foreign" in f.lower() or "currency" in f.lower() for f in flags)


def test_guard_same_currency_foreign_not_blanked():
    # Vanguard (5347.TWO): trades AND reports in TWD -> NOT a trap -> yfinance's
    # clean ratios pass through (the old 'financial != USD' guard wrongly blanked these).
    info = {"currency": "TWD", "financialCurrency": "TWD"}
    fresh = {"fwd_pe": 28.0, "ev_ebitda": 25.6, "fcf_yield": -5.97, "ps": 7.56,
             "roic": 10.0, "gross_mgn": 27.9, "fcf_mgn": -10.0, "nd_ebitda": 0.2,
             "rev_3y_cagr": 5.0, "rev_yoy": 8.0, "eps_yoy": 12.0}
    writes, flags = roi.apply_guards(info, fresh, _blank_existing())
    assert writes["ev_ebitda"] == 25.6 and writes["ps"] == 7.56 and writes["fcf_yield"] == -5.97


def test_guard_blanks_and_flags_a_missing_value_never_keeps_the_old_one():
    # 2026-11-20: a missing field is written blank and flagged, so an
    # old-quarter value never sits in a live score (was: kept prior)
    info = {"financialCurrency": "USD", "_fcf_note": "no statement FCF: ..."}
    fresh = {k: None for k in roi.OBJ_COLS}
    fresh["fwd_pe"] = 40.0
    existing = _blank_existing()
    existing["roic"] = 18.5
    existing["fcf_yield"] = 25.66
    writes, flags = roi.apply_guards(info, fresh, existing)
    assert writes["roic"] is None and writes["fcf_yield"] is None
    assert writes["fwd_pe"] == 40.0
    assert any(f.startswith("fcf_yield: BLANK, data gap") and "25.66" in f
               and "no statement FCF" in f for f in flags)
    assert any(f.startswith("roic: BLANK, data gap") for f in flags)


def _eps(fresh_eps, existing_eps, reason=None, note=None):
    info = {"financialCurrency": "USD"}
    if note:
        info["_eps_note"] = note
    fresh = {k: 10.0 for k in roi.OBJ_COLS}
    fresh["eps_yoy"] = fresh_eps
    if reason:
        fresh["_eps_reason"] = reason
    existing = {k: 9.0 for k in roi.OBJ_COLS}
    existing["eps_yoy"] = existing_eps
    return roi.apply_guards(info, fresh, existing)


# Rule 15 amended 2026-11-20 (Dom): always write the reported number. These
# replace the earlier keep-blank / 300%-withhold / keep-prior / override tests.

def test_eps_yoy_writes_the_reported_number_over_a_blank():
    writes, _ = _eps(50.0, None)
    assert writes["eps_yoy"] == 50.0


def test_eps_yoy_writes_extreme_numbers_no_withhold():
    writes, flags = _eps(8478.6, 105.7)
    assert writes["eps_yoy"] == 8478.6
    assert not any("withheld" in f for f in flags)


def test_eps_yoy_writes_normal_numbers():
    writes, flags = _eps(80.0, 70.0)
    assert writes["eps_yoy"] == 80.0 and flags == []


def test_eps_yoy_loss_quarter_writes_the_stand_in_with_reason():
    # 2026-11-20 (Dom): a loss quarter scores bottom band instead of blank
    writes, flags = _eps(-100.0, 25.0, reason="loss_now",
                         note="quarter 2026-09-30 net income -263M <= 0 — a loss quarter")
    assert writes["eps_yoy"] == -100.0
    assert any("-263M" in f for f in flags)


def test_eps_yoy_data_gap_blanks_and_is_flagged_loudly_never_keeps_prior():
    # a prior value describes an older quarter: stale data, not kept
    writes, flags = _eps(None, 80.0, reason="no_data")
    assert "eps_yoy" in writes and writes["eps_yoy"] is None
    assert any("BLANK, data gap" in f for f in flags)


def test_eps_yoy_computed_value_is_written_and_noted():
    writes, flags = _eps(12.5, 11.0, reason="computed",
                         note="Yahoo growth figure missing; computed from statement net income")
    assert writes["eps_yoy"] == 12.5
    assert any("computed from statement" in f for f in flags)


# ---------------------------------------------------------------------------
# Task 4: row read/write helpers
# ---------------------------------------------------------------------------

def _ws_one_row():
    wb = Workbook()
    ws = wb.active
    # 38 columns; put a sentinel in every subjective col so we can prove they're untouched
    for c in range(1, 39):
        ws.cell(row=2, column=c, value=f"S{c}")
    return ws


def test_write_row_only_touches_objective_and_meta():
    ws = _ws_one_row()
    writes = {"fwd_pe": 41.1, "ps": None}
    touched = roi.write_row(ws, 2, writes, dma_value=78.0, today_iso="2026-06-24")
    assert ws.cell(row=2, column=5).value == 41.1
    assert ws.cell(row=2, column=8).value is None
    assert ws.cell(row=2, column=29).value == 78.0
    assert ws.cell(row=2, column=4).value == "2026-06-24"
    # subjective cols untouched
    for c in (20, 21, 22, 23, 24, 26, 27, 28, 31, 32, 33, 34, 38):
        assert ws.cell(row=2, column=c).value == f"S{c}"
    # score/formula cols untouched
    for c in (9, 10, 15, 19, 25, 30, 35, 36, 37):
        assert ws.cell(row=2, column=c).value == f"S{c}"
    assert set(touched) == {4, 5, 8, 29}


def test_read_existing_pulls_objective_keys():
    ws = _ws_one_row()
    ws.cell(row=2, column=11, value=18.5)
    existing = roi.read_existing(ws, 2)
    assert existing["roic"] == 18.5
    assert set(existing) == set(roi.OBJ_COLS)


# ---------------------------------------------------------------------------
# Task 5: refresh() orchestration
# ---------------------------------------------------------------------------

def test_refresh_dry_run_writes_nothing(tmp_path):
    # build a scoring workbook with NVDA + a layer in col 3
    wb = Workbook(); ws = wb.active; ws.title = "Watchlist"
    ws.append(["Ticker", "Company", "Layer", "Last Updated"] + [None]*34)
    ws.append(["NVDA", "Nvidia", "06 Silicon", "2026-01-01"] + [None]*34)
    sp = tmp_path / "scoring.xlsx"; wb.save(sp)

    def fake_fetch(ticker, layer):
        info = {"financialCurrency": "USD"}
        fresh = {k: 10.0 for k in roi.OBJ_COLS}
        return info, fresh

    rep = roi.refresh(["NVDA"], dry_run=True, scoring_path=sp,
                      fetcher=fake_fetch, dma_fetcher=lambda t: 70.0,
                      today=dt.date(2026, 6, 24))
    # nothing written: Last Updated still original
    ws2 = load_workbook(sp)["Watchlist"]
    assert ws2.cell(row=2, column=4).value == "2026-01-01"
    assert ws2.cell(row=2, column=5).value is None
    assert rep["wrote"] is False


def test_refresh_live_writes_and_bumps_last_updated(tmp_path):
    wb = Workbook(); ws = wb.active; ws.title = "Watchlist"
    ws.append(["Ticker", "Company", "Layer", "Last Updated"] + [None]*34)
    ws.append(["NVDA", "Nvidia", "06 Silicon", "2026-01-01"] + [None]*34)
    sp = tmp_path / "scoring.xlsx"; wb.save(sp)

    def fake_fetch(ticker, layer):
        return {"financialCurrency": "USD"}, {k: 10.0 for k in roi.OBJ_COLS}

    roi.refresh(["NVDA"], dry_run=False, scoring_path=sp,
                fetcher=fake_fetch, dma_fetcher=lambda t: 70.0,
                today=dt.date(2026, 6, 24))
    ws2 = load_workbook(sp)["Watchlist"]
    assert ws2.cell(row=2, column=4).value == "2026-06-24"
    assert ws2.cell(row=2, column=5).value == 10.0
    assert ws2.cell(row=2, column=29).value == 70.0


def test_guard_ev_ebitda_nd_ebitda_blank_through_on_none():
    """ev_ebitda and nd_ebitda blank on fresh None, with the deliberate-blank
    reason in the flag. Since 2026-11-20 every key blanks on None (roic too)."""
    info = {"financialCurrency": "USD"}
    # Fresh: ev_ebitda + nd_ebitda are None (e.g. non-positive EBITDA); all others have values
    fresh = {k: 10.0 for k in roi.OBJ_COLS}
    fresh["ev_ebitda"] = None
    fresh["nd_ebitda"] = None
    fresh["roic"] = None  # also None — but roic is NOT in _BLANK_THROUGH_ON_NONE
    # Existing: every key has a prior non-blank value
    existing = {k: 9.0 for k in roi.OBJ_COLS}

    writes, flags = roi.apply_guards(info, fresh, existing)

    # ev_ebitda and nd_ebitda: present in writes as None (cell blanked, not kept stale)
    assert "ev_ebitda" in writes and writes["ev_ebitda"] is None, (
        "ev_ebitda fresh None over non-blank existing must blank-through (guard-2)"
    )
    assert "nd_ebitda" in writes and writes["nd_ebitda"] is None, (
        "nd_ebitda fresh None over non-blank existing must blank-through (guard-2)"
    )
    # A flag must mention the blanking for at least one of these keys
    assert any(
        ("ev_ebitda" in f or "nd_ebitda" in f) and "blank" in f.lower()
        for f in flags
    ), f"Expected a blanked flag for ev_ebitda/nd_ebitda in: {flags}"

    assert "roic" in writes and writes["roic"] is None


def test_refresh_isolates_per_ticker_fetch_error(tmp_path):
    # A transient fetch error on one ticker must not abort the whole run:
    # the bad row is left unchanged + flagged; later tickers still process.
    wb = Workbook()
    ws = wb.active
    ws.title = "Watchlist"
    ws.append(["Ticker", "Company", "Layer", "Last Updated"] + [None] * 34)
    ws.append(["BAD", "Bad Inc", "06 Silicon", "2026-01-01"] + [None] * 34)
    ws.append(["NVDA", "Nvidia", "06 Silicon", "2026-01-01"] + [None] * 34)
    sp = tmp_path / "scoring.xlsx"
    wb.save(sp)

    def flaky(ticker, layer):
        if ticker == "BAD":
            raise RuntimeError("yfinance boom")
        return {"financialCurrency": "USD"}, {k: 10.0 for k in roi.OBJ_COLS}

    rep = roi.refresh(["BAD", "NVDA"], dry_run=False, scoring_path=sp,
                      fetcher=flaky, dma_fetcher=lambda t: 70.0,
                      today=dt.date(2026, 6, 24))
    ws2 = load_workbook(sp)["Watchlist"]
    # BAD row untouched (no clobber with bad data)
    assert ws2.cell(row=2, column=4).value == "2026-01-01"
    assert ws2.cell(row=2, column=5).value is None
    # NVDA still processed
    assert ws2.cell(row=3, column=4).value == "2026-06-24"
    assert ws2.cell(row=3, column=5).value == 10.0
    # error surfaced as a flag
    assert any("BAD" in f and "fetch error" in f.lower() for f in rep["flags"])


def test_a_missing_revenue_row_prints_one_summary_flag(tmp_path):
    # Yahoo dropped "Total Revenue" for every ticker on 2026-12-13
    wb = Workbook()
    ws = wb.active
    ws.title = "Watchlist"
    ws.append(["Ticker", "Company", "Layer", "Last Updated"] + [None] * 34)
    for t in ("AAA", "BBB", "CCC"):
        ws.append([t, t, "06 Silicon", "2026-01-01"] + [None] * 34)
    sp = tmp_path / "scoring.xlsx"
    wb.save(sp)

    def fetch(ticker, layer):
        info = {"financialCurrency": "USD"}
        if ticker != "CCC":
            info["_rev_row"] = "REVENUE ROW: used 'Operating Revenue'"
        return info, {k: 10.0 for k in roi.OBJ_COLS}

    rep = roi.refresh(["AAA", "BBB", "CCC"], dry_run=True, scoring_path=sp,
                      fetcher=fetch, dma_fetcher=lambda t: 70.0,
                      today=dt.date(2026, 12, 13))
    hits = [f for f in rep["flags"] if f.startswith("REVENUE ROW")]
    assert len(hits) == 1 and "2 of 3 names (AAA, BBB)" in hits[0]


def test_module_imports_without_yfinance():
    # The site deploy runs `pytest tests` with ONLY openpyxl+pytest installed
    # (no yfinance). This module must import cleanly there — yfinance/batch_score
    # imports are lazy. Simulate by blocking yfinance in a subprocess.
    import subprocess, sys, textwrap
    code = textwrap.dedent('''
        import sys
        class _Block:
            def find_spec(self, name, path=None, target=None):
                if name == "yfinance" or name.startswith("yfinance."):
                    raise ModuleNotFoundError("No module named 'yfinance'")
                return None
        sys.meta_path.insert(0, _Block())
        import scripts.refresh_objective_inputs as roi
        assert "yfinance" not in sys.modules, "yfinance imported at module load"
        assert "batch_score" not in sys.modules, "batch_score imported at module load"
        # pure paths must work without yfinance
        roi.apply_guards({"financialCurrency": "USD"},
                         {k: 1.0 for k in roi.OBJ_COLS},
                         {k: None for k in roi.OBJ_COLS})
        roi.mw_staleness_flag("NVDA", "06 Silicon", __import__("datetime").date(2026,6,24))
    ''')
    repo_root = Path(__file__).resolve().parent.parent
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True,
                       cwd=str(repo_root))
    assert r.returncode == 0, f"import-without-yfinance failed:\n{r.stderr}"


# ---------------------------------------------------------------------------
# Dry-run preview: a dry run must report what a live run WOULD change.
# Regression for the 2026-08-13 earnings-sentinel finding — `touched` was
# computed only inside `if not dry_run:`, so --dry-run always reported an
# empty list and the step-4 review gate could not see a tier-moving change.
# ---------------------------------------------------------------------------

def _preview_scoring(tmp_path, name="scoring.xlsx"):
    """Watchlist with one row carrying pre-existing objective values."""
    wb = Workbook(); ws = wb.active; ws.title = "Watchlist"
    ws.append(["Ticker", "Company", "Layer", "Last Updated"] + [None] * 34)
    ws.append(["NVDA", "Nvidia", "06 Silicon", "2026-01-01"] + [None] * 34)
    ws.cell(row=2, column=5, value=30.0)    # fwd_pe — will change to 10.0
    ws.cell(row=2, column=8, value=10.0)    # ps     — fetched value is identical
    ws.cell(row=2, column=29, value=44.2)   # 50DMA  — will change to 70.0
    p = tmp_path / name
    wb.save(p)
    return p


def _preview_fetch(ticker, layer):
    return {"financialCurrency": "USD"}, {k: 10.0 for k in roi.OBJ_COLS}


def test_dry_run_reports_same_touched_cols_as_live(tmp_path):
    dry_path = _preview_scoring(tmp_path, "dry.xlsx")
    live_path = _preview_scoring(tmp_path, "live.xlsx")

    kw = dict(fetcher=_preview_fetch, dma_fetcher=lambda t: 70.0,
              today=dt.date(2026, 8, 13))
    dry = roi.refresh(["NVDA"], dry_run=True, scoring_path=dry_path, **kw)
    live = roi.refresh(["NVDA"], dry_run=False, scoring_path=live_path, **kw)

    assert dry["rows"][0]["touched"] == live["rows"][0]["touched"]
    assert dry["rows"][0]["touched"], "dry run must not report an empty touched set"

    # ...and the dry run still wrote nothing
    ws = load_workbook(dry_path)["Watchlist"]
    assert ws.cell(row=2, column=4).value == "2026-01-01"
    assert ws.cell(row=2, column=5).value == 30.0
    assert ws.cell(row=2, column=29).value == 44.2
    assert dry["wrote"] is False


def test_dry_run_reports_old_to_new_per_changed_column(tmp_path):
    sp = _preview_scoring(tmp_path)
    rep = roi.refresh(["NVDA"], dry_run=True, scoring_path=sp,
                      fetcher=_preview_fetch, dma_fetcher=lambda t: 70.0,
                      today=dt.date(2026, 8, 13))

    changes = {c["col"]: c for c in rep["rows"][0]["changes"]}

    # fwd_pe 30.0 -> 10.0 is exactly the kind of value the review gate exists
    # to surface (rule 27 market-cap corruption shows up as a ratio like this)
    assert changes[5]["field"] == "fwd_pe"
    assert changes[5]["old"] == 30.0
    assert changes[5]["new"] == 10.0

    assert changes[29]["old"] == 44.2 and changes[29]["new"] == 70.0
    assert changes[4]["old"] == "2026-01-01" and changes[4]["new"] == "2026-08-13"

    # a column whose fetched value equals the existing one is written but is
    # NOT a change — it must not add noise to the review
    assert 8 not in changes


def test_live_run_reports_the_same_changes_as_the_dry_run(tmp_path):
    dry_path = _preview_scoring(tmp_path, "dry.xlsx")
    live_path = _preview_scoring(tmp_path, "live.xlsx")

    kw = dict(fetcher=_preview_fetch, dma_fetcher=lambda t: 70.0,
              today=dt.date(2026, 8, 13))
    dry = roi.refresh(["NVDA"], dry_run=True, scoring_path=dry_path, **kw)
    live = roi.refresh(["NVDA"], dry_run=False, scoring_path=live_path, **kw)

    assert dry["rows"][0]["changes"] == live["rows"][0]["changes"]


def test_format_row_lines_show_old_to_new(tmp_path):
    """The operator must SEE the deltas — the report dict alone never reaches them."""
    row_rep = {
        "ticker": "VST",
        "touched": [4, 5, 17],
        "changes": [
            {"col": 5, "field": "fwd_pe", "old": 14.117, "new": 14.124},
            {"col": 17, "field": "rev_yoy", "old": 43.4, "new": -5.5},
        ],
        "flags": [],
    }
    lines = roi.format_row_lines(row_rep, dry_run=True)
    text = "\n".join(lines)

    assert "VST" in text
    assert "would write" in text          # dry run must not claim it wrote
    assert "rev_yoy" in text
    assert "43.4" in text and "-5.5" in text
    assert "->" in text or "→" in text


def test_format_row_lines_live_says_wrote(tmp_path):
    row_rep = {"ticker": "VST", "touched": [4], "changes": [], "flags": []}
    text = "\n".join(roi.format_row_lines(row_rep, dry_run=False))
    assert "wrote" in text and "would write" not in text


def test_format_row_lines_flags_no_change_explicitly(tmp_path):
    """An empty change set must read as 'nothing would change', not as silence."""
    row_rep = {"ticker": "NVDA", "touched": [4, 5], "changes": [], "flags": []}
    text = "\n".join(roi.format_row_lines(row_rep, dry_run=True))
    assert "no value changes" in text.lower()


def test_negative_ebitda_stand_in_flags_are_surfaced():
    # batch_score writes 99 (net debt) / 0 (net cash) when EBITDA <= 0
    info = {"financialCurrency": "USD",
            "_nd_flags": ["ND/EBITDA: EBITDA non-positive — scored as net debt (99, worst band)"]}
    fresh = {k: 10.0 for k in roi.OBJ_COLS}
    fresh["nd_ebitda"] = 99.0
    existing = {k: 9.0 for k in roi.OBJ_COLS}
    existing["nd_ebitda"] = None
    writes, _ = roi.apply_guards(info, fresh, existing)
    assert writes["nd_ebitda"] == 99.0


def test_refresh_reports_sec_fallback_flags(tmp_path):
    """SEC companyfacts fallback (2026-11-20): which inputs came from SEC, and
    lagging names SEC could not help, reach the operator's flag list."""
    wb = Workbook(); ws = wb.active; ws.title = "Watchlist"
    ws.append(["Ticker", "Company", "Layer", "Last Updated"] + [None]*34)
    ws.append(["TER", "Teradyne", "04 Semi Equipment", "2026-01-01"] + [None]*34)
    sp = tmp_path / "scoring.xlsx"; wb.save(sp)
    sec_line = "SEC: roic 33.78 replaces Yahoo 31.27 (Yahoo statements end 2026-06-30)"

    def fake_fetch(ticker, layer):
        return ({"financialCurrency": "USD", "_sec_flags": [sec_line]},
                {k: 10.0 for k in roi.OBJ_COLS})

    rep = roi.refresh(["TER"], dry_run=True, scoring_path=sp,
                      fetcher=fake_fetch, dma_fetcher=lambda t: 70.0,
                      today=dt.date(2026, 11, 20))
    assert f"TER: {sec_line}" in rep["flags"]

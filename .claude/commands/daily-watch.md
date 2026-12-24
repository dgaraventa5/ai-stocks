---
description: Weekday watch — earnings sentinel (brief, then re-score) plus news and filing watch on holdings and the top 25
---

Run the daily watch. This is normally an unattended scheduled run: do not stop
to ask questions. **Read `docs/ops/scheduled-runs.md` first and follow its run
sequence and limits exactly** (preflight → branch → job → test → land →
report → release). Read CLAUDE.md rules 9, 12, 25, 26, 29, 31, 35.

Scope: current holdings ∪ top 25 tradable ranks (the earnings-sentinel scope).
Frontier Lab Sleeve names in the book (rule 41) are holdings.

## 1. Preflight

`python3 scripts/scheduled_run.py preflight --job daily-watch` — exit 75 means
run it again, exit 1 means notify with the problems and stop.

## 2. Detect

Run these three separately and note each exit code. Run together, only the
last code would be seen.

```bash
python3 scripts/earnings_sentinel.py                       # briefing_due / rescore_due / flagged / blocked
```

```bash
python3 scripts/scheduled_run.py scan-filings --scope watch --days 4 --out "$TMPDIR/filings.json"
```

```bash
python3 scripts/refresh_targets.py --check                 # exit 1 = a model event is pending
```

`earnings_sentinel.py` exit 1 (`blocked: true`) means too many Yahoo or SEC
lookups failed — report the earnings check as UNCHECKED, never as quiet, and
skip step 4 this run (nothing gets marked, so the re-score stays due).

Every name in `flagged` is one the sentinel could not clear. Report a failed
or missing lookup; do not guess. A flag naming an Item 2.02 8-K is an earnings
report the calendar missed: brief it in step 3 with the filing date as
`report_date` unless a briefing already covers it, and re-score it in step 4
once a close after that date exists. Those marks clear the flag.
`not_cross_checkable` lists filers with no 8-Ks to compare; that is normal and
is not a flag.

`scan-filings` exit 1 means SEC lookups failed — report the window as
UNCHECKED, never as quiet. Drop filings already recorded in the name's
`news-log.md` (the 4-day window overlaps on purpose so weekends are covered).

The scan also lists annual and quarterly reports (10-K, 10-Q, 20-F, 40-F;
`"report": true`, names under `reports`). They carry what the earnings release
leaves out. Read each one for: customer and supplier concentration, new debt,
guarantees or customer financing, legal proceedings and investigations, risk
factors that are new since the last report, and events after the period end.
Something material there is news for step 3, with the filing and note cited.

Then the news watch: `python3 scripts/news_watch.py --days 2 --out
"$TMPDIR/news.json"`. It covers holdings ∪ top 25 ∪ every name with a live
entry hold, one dated Google News query per name, and prints a one-line summary
(`news FROM..TO: N names looked up, F failed, E empty; hinted: …`). Exit 1
(BLOCKED or THIN) means the news window is **UNCHECKED, never quiet**. Read
every `hint: true` item first, then skim the rest. A headline is a lead, not a
source: before logging anything possibly material, confirm it from its
publisher or a wire report (WebSearch in `extended` mode, or WebFetch).
Plaintiff-firm "investors encouraged to contact" releases are solicitations,
not news; a filed docket number is news. **Never use a `standard`-mode
WebSearch with a date in the query as the news check** — from 2026-10-29 to
11-12 that returned year-old and evergreen pages and logged NVDA's CEO story
as "no dated in-window news" for two weeks.

**Material** means it could change a thesis or a rating: customer win or loss,
guidance change, capacity or capex announcement, CEO/CFO/CTO change,
acquisition or divestiture, large financing, a regulator or court action, an
auditor or going-concern change, a credible competitive or product shock.
Price moves, analyst targets, dividends and conference appearances are not.

**Quiet day** = nothing due, nothing material, `--check` green, `flagged`
empty, the sentinel and `scan-filings` both exit 0, and `news_watch.py` exits
0. Branch, then
`python3 scripts/scheduled_run.py log --text "quiet (scope N, filings F, news I items / M names); <any
not-material or could-not-verify items, one clause each>"`, then the protocol's
inbox step (3b), then `land` and
`merge` per the protocol, release the lock, and stop. No Notion page, no
notification. Most days end here.

On every other day, log one line the same way before landing (what reported,
what moved, what needs Dom, every flagged or UNCHECKED item, and the
`news I items / M names` count). A day that is
not quiet only because of a flag or failed lookup still gets the Notion page
and notification: lead with what could not be checked.

## 3. Earnings — briefing phase (`briefing_due`, at most 8 names, highest rank first)

For each: read the earnings 8-K exhibit from EDGAR (and the call transcript if
published), then write `per-stock/{T}/context-{date}.md` — headline numbers
vs consensus, guidance, what changed vs the prior briefing, and which rating
dimensions look affected. Append one line to `news-log.md`. Mark with
`python3 scripts/earnings_sentinel.py --mark briefed {T} {report_date}`.
A revenue or EPS surprise beyond ±15%, or gross margin moving more than
500bps sequentially, is a rule-9 immediate flag — lead the report with it.
If the name is MSFT, GOOGL, AMZN, META or ORCL, also follow `/capex-update {T}`:
their spending is the demand behind every other name.

## 4. Earnings — re-score phase (`rescore_due`, once for the whole set)

```bash
python3 scripts/refresh_objective_inputs.py {TICKERS} --dry-run   # look for corrupt values first
python3 scripts/refresh_objective_inputs.py {TICKERS}
python3 scripts/momentum_50dma.py {TICKERS}
python3 scripts/momentum_ratings.py {TICKERS}
python3 scripts/refresh_reverse_dcf.py {TICKERS}
python3 scripts/recalc_watchlist.py --sync
python3 scripts/earnings_sentinel.py --mark rescored {T} {report_date}   # each ticker
```

Rule 40: `ANT` (and OpenAI once its ticker is added on IPO day) skip the IPO
trading-day floors for M2 and 50DMA %.

Record before/after Total Score and rank for each. Flag, do not fix:
"BLANK, data gap" EPS YoY cells (rule 15 writes the reported number; a data-gap
blank is a Yahoo problem worth naming), Layer-9 MW denominators (rule 13),
TTM-vs-MRQ gaps over 10 points (rule 9). Fix a stale MW figure from the new
filing in `capacity-mw.json` (same `basis`, source cited) before the re-score.

## 5. Material news (at most 3 names per run; holdings first)

For each: append the `news-log.md` line (date + source + one sentence). If the
event bears on a rating of a holding or a top-40 name, run
`/refresh-context {T}` to write a dated briefing, then re-rate that dimension
per the protocol's "Rating changes". For any other name, queue it instead:
`python3 scripts/audit_rating_integrity.py --queue {T} --why "<event>"`.
Do not move a rating to cross a threshold. If a rating changed, run
`python3 scripts/recalc_watchlist.py --sync` once.

If the name is NOT held and the event is one of the rule-35 kinds (new
government enforcement action, securities case filed in the last 90 days,
guidance cut, transformative transaction), add an entry hold to
`00-master/entry-holds.json` with `reason`, `source`, `set`, an `expires` just
after its next earnings date, and `review_event`. Never edit or remove an
existing hold.

## 6. Model

If step 4 ran, `recalc --sync` already ran the portfolio step. Otherwise, if
`--check` was red in step 2, run `python3 scripts/refresh_targets.py` (this is
the confirming run for an exit clock, or a newly enterable name). Then
`python3 scripts/capitulation_flag.py {exit-side tickers} --log-forecast` for
any name exiting or on an exit clock (rule 32-A).

Then `python3 scripts/portfolio_theses.py`. For any name it lists, write section
1 of its `thesis.md` per rule 39: three sentences from the latest briefing, no
dates or status notes.

Report exactly what the model did: entered, exited, clock started (and the
date it can confirm), deferred by the entry gate, or nothing.

## 7. Test, land, report

Per the protocol, including the inbox step (3b) before landing. Notion page `Daily Watch — {date}`:

- **What happened** — two or three sentences.
- **Earnings** — table: ticker, result vs consensus, score and rank before → after.
- **News** — one line per material item with its source link.
- **Ratings changed** — each with its source and undo id.
- **Model** — events, exit clocks, entry holds added; and any buys the data check left off a ticket.
- **Needs you** — only what this run added to Dom's inbox (often nothing), then the `dom_inbox.py summary` line and the Dom inbox table link.
- **Could not verify** — anything unchecked or undated, and every `flagged` name with its reason.

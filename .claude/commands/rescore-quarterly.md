---
description: Quarterly rescore of all stale Watchlist rows (designed for /goal mode)
---

Run the quarterly rescore for the AI Supply Chain Research project. Refer to CLAUDE.md.

**This command is designed for `/goal` mode.**

## Scheduled (unattended) runs — rule 37

When this runs from the scheduler (the 22nd of Feb, May, Aug and Nov at 12:00
Pacific, on this Mac), read `docs/ops/scheduled-runs.md` and follow its run
sequence and limits exactly, with `--job quarterly-rescore`. Differences from an
attended run:

- **Before step 0**, run `python3 scripts/audit_rating_integrity.py --summary`.
  A GATE violation (including a held or top-25 name whose only briefing is
  over 90 days old) goes at the top of the report as a failure; an UNCHECKED
  line goes there as "could not check", never as clean. The rescore
  continues for every other name (rule 12). Rating changes follow the
  protocol's "Rating changes".
- **Step 0** is bounded: `/refresh-context` for at most 8 names, holdings first,
  then top-25 names with no briefing in the last 30 days. Every other ✓✓ or ✓✓✓
  name stays with the weekly `/rating-research` rotation. List the names skipped.
- **Step 2** refreshes with `python3 scripts/refresh_objective_inputs.py {TICKERS}`
  (dry-run first), then `python3 scripts/momentum_50dma.py`,
  `python3 scripts/momentum_ratings.py`,
  `python3 scripts/refresh_reverse_dcf.py` and
  `python3 scripts/recalc_watchlist.py --sync`.
- **Step 5** appends the `ew_events` entry but does NOT run
  `track_performance.py`. `daily-refresh.yml` is the only scheduled writer of the
  series and rebuilds it on its next run.
- **Step 6** runs as written. BSS at or below 0 is a finding for the report, and
  changes nothing.
- Before landing, record asks and run the protocol's inbox step (3b).
- Publish the Notion page `Quarterly Rescore — {date}`, with the inbox
  summary line and table link.

## Completion criteria

- [ ] Every Watchlist row with Last Updated > 90 days has refreshed financial inputs
- [ ] Last Updated set to today for each refreshed row
- [ ] No 1-5 rating modified except through `momentum_ratings.py` / `apply_ratings.py`
- [ ] `/tracking/quarterly-rescore-{YYYY}-Q{N}.md` exists with these sections:
  - Tier changes (e.g., ✓ → ✓✓, or ? → ✓) with score decomposition for each
  - Top 10 score increases (with which category drove it)
  - Top 10 score decreases (with which category drove it)
  - New names to consider (from recent 13F adds or news mentions)
  - Names to drop (✗ tier for 2 quarters running)
  - Top 15 by current Total Score
- [ ] No formula errors in the spreadsheet after save

## Execution

0. **For any row with Tier ✓✓ or ✓✓✓: MANDATORY invoke /refresh-context $TICKER.** The high-conviction names get a fresh-research pass at every quarterly rescore — these are the names where stale models cost real money. Lower-tier names can skip the research pass (objective input refresh is enough). See `.claude/commands/refresh-context.md`.
1. Identify stale rows (Last Updated > 90 days ago)
2. Re-pull financial inputs ticker by ticker. Respect SEC EDGAR rate limits (10 req/sec). yfinance can run more freely but throttle if errors appear.
3. Update Last Updated to today for each refreshed row
4. Compare current scores against the prior quarterly-rescore report
5. **Re-baseline the EW benchmark to the current universe.** After scores settle, append a new `ew_events` entry to `tracking/performance-config.json`: `{"date": "<next trading day>", "roster": [<all score>=70 tickers>]}`. Use the *next* trading day (not today) as the splice date so no already-observed bar is rewritten — the chain-link preserves prior history and drives EW returns from the new roster forward (see `portfolio_model.ew_roster_events`/`ew_growth`). Then rebuild the series: `python3 scripts/track_performance.py --series-only`. This keeps the EW skill-test tracking the live universe as it evolves instead of drifting against the frozen roster.
6. **Regenerate the calibration report (Rule #17 — the absolute-lens stress test).** Run `python3 scripts/calibration_report.py`. Review `tracking/calibration-report.md`: the headline Brier / BSS, the reliability table, and the per-dimension / per-layer breakdown. **BSS ≤ 0 on a dimension means those ratings add nothing over forecasting the cohort base rate** — surface it for a human decision (investigate or stop trusting the dimension); do NOT auto-reweight anything (rule 12). Calibration is the external standard that catches the uniform cohort bias the sort order hides.
7. Write the rescore report — note any rating changes that came out of /refresh-context briefings, with citations, and record the EW re-baseline (roster delta: added/dropped names)

## Report

When goal is met, print the top 15 tickers by Total Score so I see my priority queue for the next quarter.

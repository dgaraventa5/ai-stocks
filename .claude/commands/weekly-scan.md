---
description: Weekly material news scan across the watchlist
---

Run the weekly news scan per CLAUDE.md.

## Scheduled (unattended) runs — rule 37

When this runs from the scheduler (Saturday 08:00 Pacific, on this Mac), read
`docs/ops/scheduled-runs.md` and follow its run sequence and limits exactly,
with `--job weekly-scan`. Differences from an attended run:

- **Step 2** uses `python3 scripts/scheduled_run.py scan-filings --scope all
  --days 8 --out "$TMPDIR/filings.json"` (exit 1 = SEC lookups failed: report
  the window as UNCHECKED and stop the scan — do NOT fall back to web search
  and call it a scan). Read the material filings with parallel subagents.
  The scan lists annual and quarterly reports too (`"report": true`, names
  under `reports`). Read those of holdings and the top 40 in full for customer
  concentration, new debt or customer financing, legal proceedings, new risk
  factors and events after the period end; `/daily-watch` has usually read the
  top 25 already, so skip any already in the name's `news-log.md`. For every
  other name, list the report in the scan file and read it only if an 8-K or
  the news points at it.
- **Step 6** refreshes EVERY name, every week (2026-11-20):
  `python3 scripts/refresh_objective_inputs.py all` (dry-run first), then
  `python3 scripts/momentum_50dma.py`, `python3 scripts/momentum_ratings.py`
  (measures and applies M1–M3 for every tradable name; rule 40 bypasses
  the IPO trading-day floors for `MOMENTUM_BYPASS_TICKERS`),
  `python3 scripts/refresh_reverse_dcf.py` and
  `python3 scripts/recalc_watchlist.py --sync`. About ten minutes. Report
  every "BLANK, data gap", "no statement FCF" and "EV/MW ... stale" flag by
  name at the top of the report (missing data is a finding, never routine),
  after fixing the ones a filing settles, capacity figures included.
  Untradeable names (rule 30 benchmarks: foreign local listings and the
  broker-untradeable OTC ADRs) get one separate line listing their gaps;
  they are benchmarks only and need no other follow-up.
- **Step 7** — `recalc --sync` already ran the portfolio step; do not run
  `refresh_targets.py` a second time.
  Then run `python3 scripts/portfolio_theses.py` and write a rule-39 thesis
  for any name it lists.
- **Step 8** — change ratings only per the protocol's "Rating changes". Then
  run `python3 scripts/apply_ratings.py recent --days 7` and put its table in
  the report as **"Ratings changed this week"**, with the line "to undo one,
  give me its id". The first momentum pass may list 200 or more: group those by
  dimension with counts, name only holdings and the top 25, and link
  `tracking/rating-changes.jsonl`. Run the protocol's inbox step (3b); "Needs
  Dom" gives this week's new items and the summary line, not the whole backlog.
- **Step 10** — heartbeat check only (10a). Skip reconciliation.
- Report how many daily-watch runs happened this week
  (the week's `daily-watch` lines in `tracking/scheduled-run-log.md`; a missing
  weekday is a missed run — say so).
- Publish the Notion page `Weekly News Scan — {date}` and append it to
  `tracking/notion-scan-links.json`.

## Steps

0. **For each ✓✓ or ✓✓✓ tier position: articulate your current mental model BEFORE scanning.** Write 1-2 sentences per name on what you currently believe about their AI thesis, customers, competitive position, and recent quarterly results. This is the lightweight version of `/refresh-context` — the diff between your articulated model and what the scan surfaces is the value of the exercise. Without this step you'll silently rationalize new news into your existing model and miss thesis-shifting signals.

   For full ✓✓✓ positions, consider invoking full `/refresh-context $TICKER` instead of just 8-K scanning, since highest-conviction names get the deepest refresh treatment.

1. **Read every ticker** from `00-master/ai_supply_chain_scoring.xlsx` Watchlist tab.

2. **For each ticker**, query SEC EDGAR for any 8-K filings in the past 7 days. Use:
   `https://data.sec.gov/submissions/CIK{cik}.json`
   Respect rate limit: 10 req/sec max. `time.sleep(0.1)` between requests.

3. **For each 8-K found**, read the filing and summarize what was disclosed in one sentence.

   **News backstop (no filing needed).** Run `python3 scripts/news_watch.py --days 7`
   (holdings ∪ top 25 ∪ entry-hold names). It catches stories no 8-K carries — NVDA's
   CEO story ran for two weeks in Oct–Nov 2026 with no filing — and covers a missed
   daily-watch run. Read every `hint: true` item, confirm anything possibly material from
   its publisher before flagging it, and drop items already in the name's `news-log.md`.
   Exit 1 means the news side is UNCHECKED; say so in the report.

4. **Flag with ⚠️** anything that could plausibly change a thesis:
   - Customer wins or losses
   - Capacity announcements
   - Executive departures (especially CEO, CFO, CTO)
   - Guidance revisions
   - Material acquisitions or divestitures
   - Financing events (equity issuance, large debt raises)
   - Going concern or auditor changes
   - Legal/regulatory actions

   **Thesis-break check.** Run `python3 scripts/thesis_watch.py` and compare the week's filings and news to each printed trigger. Lead the report with any trigger that fired, citing the source. A firing changes no rating and trades nothing: it says the reason for owning the name needs Dom's review. Exit 1 means a portfolio name has no trigger, so list it.

5. **Also check** for new 13F-HR filings in the past 7 days from the funds listed in `.claude/commands/thirteenf-delta.md` (tracked and watch-only). If found, note them — these can be followed up with `/thirteenf-delta`.

6. **Weekly objective refresh of every name (Rule #9; changed 2026-11-20).** Run `python3 scripts/refresh_objective_inputs.py all`, not only the names the 8-K scan flagged.

   **Why every name:** refreshing only names with an earnings 8-K (Item 2.02) left about 30 names on an old quarter by 2026-11-20. Foreign filers report on 6-K (ARM, NBIS, BTDR, HSAI, CAMT, TSEM), local foreign listings file nothing with the SEC (6481.T, 0981.HK), some US companies do not file results under 2.02 (OKLO, WYFI, ALNT), and a refresh run days after a print often caught Yahoo before it loaded the quarter, with nothing re-checking later. The scan listed these as "NOT CHECKABLE" and stopped there. A full weekly refresh covers all of them and lets a Yahoo lag heal by itself the next week. The 8-K list still drives briefings and the triage below.

   a. The full refresh updates every Watchlist row's objective inputs (Fwd P/E, EV/EBITDA, FCF Yield, P/S, ROIC, Gross Margin, FCF Margin, ND/EBITDA, Rev 3yr CAGR, Rev YoY, EPS YoY) and Last Updated.

   b. **Priority triage:** If the earnings beat/miss revenue or EPS estimates by >15%, or gross margin moved >500bps sequentially, flag with 📊 in the output — these are the names where stale inputs cost the most. Consider recommending a full `/earnings-update` for these names.

   c. **TTM check:** If yfinance TTM gross margin or FCF margin is >10 score points below the MRQ value (i.e., the most recent quarter is dramatically better than the trailing average), note the MRQ values in the output so the TTM limitation is visible.

   d. Compute the before/after Total Score for refreshed names. If any name's score moves by >5 points or crosses a tier boundary, flag with ⚠️ — this is a potential portfolio-level signal.

   e. **Which quarter scores rest on.** After the refreshes, run `python3 scripts/input_currency.py --scope all`. It lists names whose newest earnings 8-K is on a later quarter than Yahoo's statements, so Last Updated moved but the inputs did not. Report them as behind, list every COULD NOT CHECK name and any US-listed NOT CHECKABLE name, since its statements were never compared, and treat exit 1 as could-not-check, never as all clear. BEHIND is a prompt to look: the 8-K can be a preliminary release or a presentation.

   f. **Hyperscaler capex.** Run `python3 scripts/hyperscaler_capex.py --write` every week. It fills `tracking/hyperscaler-capex.xlsx` with each of MSFT, GOOGL, AMZN, META and ORCL's quarterly capex from SEC filings and writes nothing when no new quarter has been filed. It prints the combined total for the latest complete quarters. Exit 1 means a company could not be read, or is two or more quarters behind the others (most likely a changed XBRL tag); name it. For any of the five that reported this week, follow `/capex-update {T}` for the guidance part.

   **Why this exists:** During the 2026-05-26 MU review, 2-month-stale objective inputs after Q2 earnings caused a 14-point scoring error and a full tier miss (#23 → #4). The weekly scan already touches every name's 8-Ks; catching earnings and refreshing inputs in the same pass prevents this class of miss. If `/earnings-update` was already run on a name during the week, skip the refresh — don't duplicate work.

7. **Portfolio pipeline + weekly mark (added 2026-06-09).** After any score refreshes from Step 6:

   a. Refresh the 50DMA momentum inputs, then run the portfolio pipeline and the performance mark:
   ```bash
   python3 scripts/momentum_50dma.py
   python3 scripts/refresh_targets.py
   python3 scripts/track_performance.py
   ```

   `refresh_targets.py` is the **only writer** of the `Targets` sheet in `portfolio.xlsx` — do not hand-edit scores or tiers into it directly (Rule #18). Run it after any rescore that could change a held name's tier; use `--resize` to force a re-weight. It re-weights and logs a model event only on a membership or tier change; within-tier score drift freezes the snapshot (no churn). `refresh_targets.py` automatically recomputes Target % allocations for **all** portfolio members using the latest scores — not just ENTER/EXIT events. A tier upgrade (e.g., ✓✓ → ✓✓✓ from an earnings beat) immediately increases that name's target allocation; a tier downgrade decreases it. The script outputs a flag line for each holding that changed tier, with old and new allocations. This is the mechanism that keeps the portfolio composition maximally weighted toward the highest-scoring names each week.

   b. Report every pipeline FLAG in the output:
   - **ENTER/EXIT/EXIT PENDING/BLOCKED** — membership changes (ENTER/EXIT are rebalance events Dom mirrors in his account)
   - **Tier changes for existing holdings** — e.g., "MU ✓✓ → ✓✓✓: allocation 7.4% → 9.8%" — these are weight shifts without a membership change; Dom may want to rebalance toward the new target
   - **Dead tickers, layer-cap or concentration warnings, manual-override collisions**

   EXIT PENDING names confirm on the *next* weekly run — call out anything confirming next week so it isn't a surprise.

   d. **Capitulation check on the exit side (Rule #32-A, added 2026-08-31).** For every name that is EXIT PENDING, EXIT, or seam-damped this run:
   ```bash
   python3 scripts/capitulation_flag.py {TICKERS} --log-forecast
   ```
   The flag is the mirror of the rule-14 expectations flag: P/S in the bottom decile of the name's own 3-year range while revenue growth holds at/above its 3-year median — the CRM-2026-06 setup (exited at max pessimism, then +53%). A firing changes NOTHING mechanically (the exit still proceeds per the rules — flag, don't assume), but surface it prominently: it says the model is selling a name priced for much worse than its fundamentals show. `--log-forecast` appends a rule-17 forecast per firing so the calibration loop learns whether the signal predicts anything before it is ever allowed near a score.

   c. Include the weekly mark (model value, returns vs SMH/QQQ/equal-weight universe) in the output. The model is the portfolio of record — membership changes logged by refresh_targets.py are rebalance events Dom mirrors in his account. Tier-driven weight shifts are reported for awareness but do not auto-log a rebalance event (only ENTER/EXIT does).

8. **Subjective-rating integrity (Rule #12, added 2026-06-10).** Run the gate + staleness audit:
   ```bash
   python3 scripts/audit_rating_integrity.py --summary
   python3 scripts/audit_rating_integrity.py   # full, if the summary shows any violations
   ```
   Report GATE violations (names carrying AI ratings with no thesis and no research briefing, or held / top-25 names whose only briefing is over 90 days old — their ratings are unbacked and should not be trusted; an UNCHECKED line means the held / top-25 lookup failed, so report it as unchecked, never as clean) and OVERDUE names: holdings and the top 40 past 90 days. Names outside that rotation are refreshed on earnings; queue one for a briefing only when this scan found something material (`--queue {T} --why "..."`). These don't block the scan, but a GATE violation in a *portfolio holding* is a flag to surface prominently. `/rating-research` handles the rotation; this step is the weekly check that it's keeping up.

9. **Resolve due forecasts (calibration loop, Rule #17, added 2026-06-26).** Grade any forecasts whose `resolution_date` has arrived:
   ```bash
   python3 scripts/resolve_forecasts.py --dry-run
   python3 scripts/resolve_forecasts.py
   ```
   Report newly **resolved** outcomes (id, outcome, the cited evidence string), anything routed to **needs_review** (needs a human-confirmed resolution), and the running **void/needs_review rate** (a high rate means the resolution rules are too vague — fix the rules, don't fudge the grades). Resolution only appends a new snapshot to `tracking/forecasts.jsonl`; it never edits a prior line.

10. **Live-pipeline health (rule #29, added 2026-08-09; ATTENDED SESSIONS ONLY — headless MCP OAuth fails, O1).** Skip silently in cloud/headless runs.

   a. Heartbeat: `python3 scripts/executor_cron.py --heartbeat-check` — report any stale pipeline jobs (recon/execute/ticket_gen with no successful run in >3 days). A stale heartbeat means the launchd runner is silently dead; that's a prominent flag, not a footnote.

   b. Reconcile: pull account state via the Robinhood MCP **read tools** (portfolio, positions, orders), write it to a scratchpad JSON, and run `python3 scripts/reconcile_account.py --account-json <path>`. If Dom deposited or withdrew cash since the last snapshot, he must declare it with `--external-flow AMOUNT` (deposit > 0, withdrawal < 0) — an undeclared flow correctly halts as an unexplained equity move (see `docs/ops/deploy-cash-runbook.md`). Report: halt status (if `tracking/live/trading-halt.flag` exists, surface its contents FIRST), drift flags, fills since last week, and any `regen_needed` names (dead unfilled orders → regenerate the ticket on the next model event).

   c. Never call MCP order tools in this or any step. Execution is `execute_ticket.py`, run by Dom or his launchd schedule only.

11. **Run health.** `python3 scripts/run_health.py` compares the run log to the schedule and sorts failed `daily-refresh.yml` runs into by-design and real. Exit 1 goes in the report, and never stops the scan.

## Output

Save to `/tracking/weekly-news-scan-{YYYY-MM-DD}.md` with these sections:
- **⚠️ Material events** (full one-sentence summary per item, plus ticker)
- **📊 Earnings refreshed** (tickers that reported this week: before/after score, TTM vs MRQ flags, any tier changes)
- **💼 Portfolio pipeline** (ENTER/EXIT/pending/blocked changes; tier-change reallocations for existing holdings with old→new Target %; weekly mark vs benchmarks; any concentration flags)
- **🩸 Capitulation flags** (Step 7d firings on exit-side names + forecasts logged; only if any)
- **🔬 Rating integrity** (gate violations + stale names from Step 8; only if any exist)
- **🧨 Thesis-break triggers** (any that fired this week, with source, and any name with no trigger; only if any)
- **🗓️ Inputs behind** (names from Step 6e whose scores rest on an old quarter, and any it could not check; only if any)
- **🏗️ Hyperscaler capex** (Step 6f: new quarters filed, combined total vs a year earlier, any guidance change over 5%, any company it could not read; only if any)
- **🎯 Calibration** (newly resolved forecasts + needs_review items from Step 9; only if any)
- **🩺 Run health** (missed runs in the last 14 days, real workflow failures, any check that could not look; only if any)
- **🔴 Live pipeline** (halt flag contents if raised; stale heartbeats; drift/regen flags from Step 10; only in attended runs)
- **Routine filings** (one-line each: ticker, filing type, generic descriptor)
- **New 13F activity** (only if any)

## If nothing material

Write "No material developments this week." and stop. Don't pad. The point of this scan is signal-to-noise, not coverage volume.

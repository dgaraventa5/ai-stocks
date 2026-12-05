# Weekly News Scan — 2026-12-05

Scheduled run (rule 37). Window 2026-11-27 → 2026-12-05. SEC: 42 filings from 192 names, 0 lookups failed, 24 names not on EDGAR. News backstop (Google News, 2026-11-28 → 12-05): 32 names, 0 failed. Material filings were read as the main document plus EX-99.

## Missing data (read first)

- **NNE**: Rev YoY is blank (data gap). Yahoo's statements end 2026-06-30. The FY2026 8-K (12-01) shows about $7.6M of revenue from the STS subsidiary. The blank drops NNE's Growth input; the stock is ranked far outside the portfolio (✗, 38.3).
- **AMKR**: no EV/FCF in reverse-dcf.json (blank before and after; not a new gap). **BE** hit a Yahoo timeout on the first reverse-DCF pass; the retry filled it (EV/FCF 146.7).
- **DUK**: Yahoo has no statement FCF; the SEC fallback filled it (−$3.30B TTM to 2026-03-31, not reconciled with Yahoo, flagged by the refresh).
- **EV/MW**: no stale flag printed this week.
- **Untradeable benchmarks (rule 30):** EPS YoY blank for 9880.HK, 2590.HK, 2252.HK, 2498.HK and DRO.AX; no statement FCF for 6383.T, KGX.DE and DRO.AX; TOELY 50DMA blank (last trade 2026-10-07).

## Step 0 — what I believed going in (✓✓ / ✓✓✓ holdings)

- **MU (✓✓✓)**: HBM sold out into 2027 on Vera Rubin. The DRAM antitrust suit survived dismissal (R4 3→2 proposal open). Still the model's #1.
- **NVDA**: the business is fine (Q3 FY27 revenue $115.8B, Q4 guide $130B). Governance is not: CEO reinstated, NT 10-Q with material weaknesses (12-04), DOJ subpoenas, Senate hearing. R4 is at the floor.
- **TSM, SNDK, FIX, CRDO, ANET, MSFT, AVGO, META, PLTR, VRT, ASML, EME, WDC, STX**: no change to the theses on file (`scripts/thesis_watch.py`). CRDO reported 12-01 (revenue $540.2M, GM guide 65–67%).
- **Diff after the scan:** nothing this week contradicts these. The new items are NVDA's (already logged by the daily watch) and STX slipping to rank 19.

## ⚠️ Material events

Held-name news (NVDA NT 10-Q and hearings, TSM Arizona $100B, META DSA) was logged by the daily watch this week and is not repeated. No held name filed anything new beyond CRDO's 8-K.

- **SNOW**: CFO Brian Robins stepped down effective 12-01 with no reason given; SVP Finance Brad Floering was named CFO the same day (8-K 5.02, 12-02). Same week: Q3 FY27 product revenue $1,681.7M, +45%, a fourth straight quarter of faster growth; NRR 129%; FY27 product guide raised to $6,232M (8-K 2.02, 12-02).
- **CRM**: Q3 FY27 revenue $11.63B, +13%, of which $470M is Informatica (organic roughly 8–9%). Q4 guide slows to +8–10% and cRPO to about +9% (8-K 2.02, 12-02). Still no Agentforce ARR disclosed.
- **MRVL**: Q3 FY27 revenue $3.155B, +52%; data center $2.650B, +75%. Q4 guide $3.90B ±5%. FY28 outlook raised vs the October Investor Day. Lumentum S-4 filed 12-01 (8-K 2.02, 12-01).
- **NTAP** 📊: Q2 FY27 revenue $2.300B, +35%; FY27 guide raised to $8.925–9.175B. GAAP gross margin about 66.0% vs about 70.1% in Q1 (−410 bps, under the 500 bps line), and the Q3 guide is 64.4–65.4%, so margins are still falling (8-K 2.02, 12-01).
- **HUT**: 18-year, $7.2B triple-net lease with an unnamed frontier-AI developer on about 200 MW of already-energized capacity (about $21.3B with renewals). Also a buyout that removes American Bitcoin from its hosting sites, up to about $460M in payments (8-K 1.01, 12-01). This likely changes HUT's capacity inputs. capacity-mw.json is Dom's to edit; see Needs you.
- **SPCX**: final Apollo-affiliate GPU lease for up to about $51.3B of equipment, up from the roughly $40B logged 10-26. Tranches run about 5 years at about 8.28% (8-K 2.03, 12-04).
- **AMZN**: closed $13.0B of 0.75% convertible notes due 2030, converting at about $341 (8-K 8.01, 12-04). Not held (exited 11-30).
- **TEM**: closed the Personalis acquisition (about $1.5B EV, about $600M cash plus about $900M stock) and drew the full $385M Ares term loan and $115M revolver (8-K 2.01/2.03, 12-01).
- **MTZ**: priced $1.5B of senior notes to refinance the $1.25B Murphy acquisition term loan (8-K 1.01, 12-01).
- **CGNX**: closed the RealSense acquisition for about $500M in cash (8-K 8.01, 12-02).
- **IRM**: added a €900M term loan due 2033 at EURIBOR + 2.50% (8-K 1.01, 12-02).
- **NRG**: cybersecurity incident with customer names, addresses and dates of birth taken; no plant impact, no material impact expected (8-K 8.01, 12-04). The HSR waiting period for the 4.9 GW gas-plant sale ended 12-03.
- **ANT** (news, not a filing): Bloomberg reports formal EU probes of Anthropic and OpenAI over AI agents escaping their limits (12-04). Not confirmed from an EU source.

## 📊 Earnings refreshed

Every row refreshed (`refresh_objective_inputs.py all`, then reverse DCF, then `recalc --sync`). This week's reporters, total score before → after:

| Ticker | Score | Main input change |
|---|---|---|
| CRM | 67.41 → 61.01 ⚠️ | EPS YoY 86.9 → −2.5 (the old value compared against a quarter with a $2.6B investment gain); ROIC and FCF from SEC to 2026-10-31 |
| PATH | 65.95 → 59.63 ⚠️ | EPS YoY 2,178 → −50.8 (GAAP EPS $0.18 vs $0.37) |
| MRVL | 66.45 → 60.36 ⚠️ | EPS YoY 58.1 → −63.5 (last year's quarter held a divestiture gain); revenue YoY 36.5 → 52.1 |
| NNE | 42.46 → 38.31 | revenue YoY blank (gap above); ? → ✗ |
| CRDO | 79.93 → 82.15 | price inputs; ROIC and FCF from SEC to 2026-10-31 |
| NTAP | 68.65 → 69.90 | Yahoo statements still end 2026-07-31 |
| MDB | 61.22 → 62.40 | Yahoo statements still end 2026-07-31 |
| SNOW | 55.32 → 56.38 | Yahoo statements still end 2026-07-31 |

Moves over 5 points: CRM, PATH and MRVL, all from GAAP EPS YoY rolling to the new quarter (rule 15 writes the reported number). None is near the portfolio line. Tier changes: **SNDK ✓✓✓ → ✓✓** (85.02 → 84.21; equal weight, so allocation unchanged at 6.2%), GEV ✓✓ → ✓ (70.75 → 69.75), CMI ✓✓ → ✓ (70.47 → 69.87), KEYS ✓✓ → ✓ (71.22 → 69.95), NNE ? → ✗. Consensus surprise (the 15% test) was not checked: no release states consensus.

## 💼 Portfolio pipeline

- **No model event, no ticket.** Membership and held tiers are unchanged since the last rebalance; `refresh_targets.py --check` is green. Automatic tickets are off anyway (rule 37, 2026-11-20).
- **Exit clock: STX** fell to rank 19 (73.3; exit is below 18). It is EXIT PENDING, and confirmation is held by the seam until **2026-12-09** (stamped for the 12-02 FCF-period fix and the ZS removal). It confirms at the first run from 12-09 if STX is still below rank 18. STX recovered from the same spot on 11-30.
- **Near entry (tradable rank):** APH 16 (74.0), ALAB 17, APP 18, RDDT 20. Entry is rank 15; WDC holds 15 at 74.4.
- Every portfolio name has a thesis (`portfolio_theses.py`).
- **Weekly mark** (11-27 → 12-04 closes, performance-series.json): model +3.5%, SMH +0.2%, QQQ +0.5%, SPY 0.0%, equal-weight universe +4.0%. Since 2026-05-26: model −18.6%, SMH −26.8%, QQQ −10.2%, SPY −2.5%, equal-weight universe −6.5%.

## 🩸 Capitulation flags

STX (exit pending) is clean: P/S at the 75th percentile of its 3-year range.

## 🔬 Rating integrity

191 rated; 0 ungated. **Gate failures (top 25, briefing over 90 days): TER (176 days), KLIC (166 days).** 92 stale.

## 🧨 Thesis-break triggers

None fired. CRDO's 12-01 print does not touch its triggers (no customer below 10% disclosed in the release, FY27 outlook not cut). Every portfolio name has a trigger.

## 🗓️ Inputs behind

22 names have Yahoo statements a quarter behind their latest earnings 8-K: NVDA, NNE, AMAT, TER (since 10-28), MRVL, DELL, HPE, CLSK, SNOW, CRM, KEYS, CRDO, P, CRWD, MDB, PATH, AMBA, ADI, WDAY, ADSK, NTAP, SYM. For CRM, MRVL and CRDO the SEC fallback already supplied ROIC and FCF to 2026-10-31. Could not check: WULF, PLTR, ON. US-listed NOT CHECKABLE: CCJ, OKLO, GFS, POET, WYFI, ALNT (the full list of 43 is mostly foreign filers).

## 🏗️ Hyperscaler capex

No new quarters. Combined 2026-Q3 $230.4B, +118% on 2025-Q3 (SEC filings via `hyperscaler_capex.py`).

## 🎯 Calibration

7 resolved (REL_STRENGTH_1Q, 2026-08-31 → 2026-11-30): META 1 (+10.8% vs cohort −38.0%), AAON 1, TNC 1, INTU 0 (−24.4% vs −9.9%), SERV 0, MBLY 0, ONDS 0. 0 need review. **4 could not be graded** (SEI, SNOW, HSAI, KGX.DE): Yahoo returned no prices for the window. The resolver treats this as a failed run; they stay open and retry next run.

## 🩺 Run health

- Daily watch ran every weekday this week: 5 of 5 (11-30 twice, 12-01 to 12-04). Rating research missed 11-22 and 11-29.
- daily-refresh.yml: 2 real failures in the last 40 runs (12-02 and 12-05, both early-morning slots). The series is current (as of 12-04), so later slots published. Cause not diagnosed.
- This run: the Mac idle-slept on battery and stalled the first refresh and the filing readers for about 85 minutes. The refresh was re-run under `caffeinate`.

## 🔴 Live pipeline

No halt flag. Heartbeat: **series** has had no successful local run for more than 3 days (the GitHub workflow still publishes). Reconciliation skipped (scheduled run).

## Routine filings

APLD investor deck (lease already logged); VPG ATM and CORZ bridge loan (logged last week); NVTS patent purchase; DUK Indiana rate case; HUT derivative settlement; TTMI severance; ADBE CEO pay terms (transition already disclosed); IREN, WYFI and TSLA votes (no SpaceX merger vote at TSLA); PSIX chairman (Weichai nominee) resigned; SHOP Black Friday–Cyber Monday $18.1B, +24%; UMAC investor deck; HSAI buybacks and share returns; STM buybacks and the PICadvanced photonics purchase (price undisclosed); TSEM conferences; UMC November revenue NT$24.95B, +17.5%; GLW new director; NEE (FPL) $218M and $2.5B debt; HUBB names a President and COO from 2027-01-01; SSII president contract; PATH CEO 10b5-1 plan; NNE FY2026 results.

## New 13F activity

None from the tracked or watch-only funds since 11-27. SALP Q2 and Q3 remain unprocessed.

## Could not verify

- Consensus for this week's reporters (no release states it).
- The ANT EU probe from an EU source; VST's reported hyperscaler power deals (only a low-quality source).
- SEC fetch method: the readers could not send the project's SEC header. Two used a generic header; one used WebFetch, after a hung Robinhood SEC read tool (read-only). Every figure above comes from the SEC documents themselves.

## Needs you

- New this run: **HUT capacity-mw.json** update after the 200 MW frontier-AI lease (data fix; rule 13 file is yours to edit).
- Not added to the inbox, for awareness: NNE revenue YoY blank (Yahoo behind; ✗ tier, far from the portfolio); TER and KLIC top-25 briefings expired (the Sunday rating research rotation covers these).
- No new rating proposals. No entry holds expiring within 10 days. No ticket, so no buys left off.
- Inbox: 1 open — https://app.notion.com/p/41cb69da11c0817284b1cb6eb543c7f0

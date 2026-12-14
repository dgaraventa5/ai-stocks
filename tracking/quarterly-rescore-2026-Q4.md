# Quarterly Rescore — 2026-12-13 (Q4 2026)

Due 2026-11-22; that run refused to start because the project folder was on a feature branch. Re-run at Dom's request on 2026-12-13, right after the weekly scan.

**Comparison base: 2026-09-18.** This is the first quarterly rescore, so there is no earlier report. Base scores were recomputed with that day's own code and workbook (commit `2bf97575`). They differ from that day's score-history rows by up to 3.7 points, because the history row was written before the day's last refresh. Source for every score here: `scripts/recalc_watchlist.py` on the two workbooks; inputs are Yahoo Finance and SEC company facts unless stated.

## Read first

- **Rating gate: pass.** 191 rated names, 0 without research, 0 expired among holdings or the top 25. 98 are past 90 days, none held or in the top 25 (`audit_rating_integrity.py`).
- **No row was over 90 days old.** The weekly scan refreshed all 216 rows earlier the same evening, so nothing was pulled again. No rating was changed.
- **Part of every move is our own scoring, not the company.** Since 09-18 we changed how we treat losses, EPS growth, missing data, forward P/E and Layer 10 AI adoption (CLAUDE.md rules 15, 21, 34, 36, 38). The split between the two was not measured.
- **Remaining blanks:** revenue growth for UEC and NNE (Yahoo is a quarter behind); ANT's 50-day trend (under 60 days of trading). The rest are untradeable benchmark names.
- **Workbook check:** no formula errors or broken references found in 1,513 formulas. This reads the formulas; Excel itself was not opened.

## Top 15 by Total Score

Ranks count tradeable names only. 6861.T (Keyence) ranks 13th overall at 75.55 but cannot be traded, so it is left out.

| Rank | Ticker | Score | Tier | Score on 09-18 |
|---|---|---|---|---|
| 1 | MU | 88.64 | ✓✓✓ | 78.42 |
| 2 | NVDA | 85.17 | ✓✓✓ | 84.62 |
| 3 | SNDK | 84.36 | ✓✓ | 78.47 |
| 4 | FIX | 84.18 | ✓✓ | 81.89 |
| 5 | TSM | 84.02 | ✓✓ | 81.88 |
| 6 | CRDO | 82.43 | ✓✓ | 81.47 |
| 7 | MSFT | 81.42 | ✓✓ | 79.00 |
| 8 | ANET | 80.85 | ✓✓ | 78.88 |
| 9 | AVGO | 78.70 | ✓✓ | 79.15 |
| 10 | VRT | 76.97 | ✓✓ | 74.58 |
| 11 | PLTR | 76.84 | ✓✓ | 72.97 |
| 12 | META | 75.96 | ✓✓ | 73.28 |
| 13 | EME | 75.32 | ✓✓ | 75.23 |
| 14 | ASML | 75.08 | ✓✓ | 61.65 |
| 15 | WDC | 74.44 | ✓✓ | 68.21 |

## Portfolio

- **No entries, exits, exit clocks or ticket.** Scores did not move in this run; `refresh_targets.py --check` is green. The 15 holdings are exactly the top 15 above.
- **Just below the line:** APH 73.75 (16), ALAB 73.70 (17), STX 73.31 (18), RDDT 73.17 (19). WDC holds 15th by 0.69 points.
- **No entry was deferred.** Automatic tickets are off, and STX's 12-09 exit still has no sell ticket (already in the inbox).

## Top 10 score increases

| Ticker | 09-18 → now | Main driver | What changed underneath |
|---|---|---|---|
| ASML | 61.65 → 75.08 (+13.4) | Quality +5.6 | The old gross margin was recorded as 0% (now 54.3%) and two value inputs were blank. Revenue growth 13.2% → 55.2% is real |
| CAMT | 57.12 → 68.86 (+11.8) | Value +6.3 | Forward P/E 32.7 → 16.5; revenue growth 2.5% → 28.0% |
| KLIC | 60.47 → 71.61 (+11.1) | Value +7.9 | Forward P/E 23.4 → 8.0; revenue growth 49.8% → 131.1% |
| BESIY | 63.60 → 74.11 (+10.5) | Value +5.6 | Not tradeable. A blank 3-year growth figure flatters it |
| MU | 78.42 → 88.64 (+10.2) | Value +5.1 | Forward P/E 6.6 → 4.1; gross margin 72.6% → 80.7% |
| GEV | 61.53 → 70.75 (+9.2) | Value +5.9 | Forward P/E 42.1 → 25.8; free cash flow margin 19.1% → 38.9% |
| CMI | 61.42 → 70.37 (+9.0) | Growth +5.8 | EPS growth −20.6% → +112.7% |
| UCTT | 50.56 → 59.26 (+8.7) | Growth +7.4 | Revenue growth 2.9% → 48.8% |
| FORM | 60.85 → 69.40 (+8.5) | Value +4.9 | Forward P/E 38.4 → 17.9; free cash flow margin 4.4% → 18.5% |
| NRG | 47.75 → 56.05 (+8.3) | Growth +5.0 | EPS growth −83.3% → +269.1% |

Most of the gains in chip equipment and memory are the same story: prices fell while earnings rose. MU's forward P/E of 4.1 says the market expects those earnings to drop.

## Top 10 score decreases

| Ticker | 09-18 → now | Main driver | What changed underneath |
|---|---|---|---|
| HIVE | 63.38 → 45.21 (−18.2) | Growth −8.5 | Revenue growth 130.5% → −2.7%; loss quarter now scored, was blank |
| TE | 49.99 → 36.86 (−13.1) | Growth −8.5 | Revenue growth 232.3% → −6.6%; loss quarter now scored |
| SSII | 53.87 → 41.08 (−12.8) | Growth −8.5 | Revenue growth 116.8% → −50.7%; loss quarter now scored |
| EQT | 70.24 → 57.88 (−12.4) | Growth −8.5 | Revenue growth 49.9% → −8.1%; EPS growth 514.2% → −17.0% |
| MOD | 66.81 → 54.95 (−11.9) | Value −5.7 | Being bought by Samsung; the bid lifted forward P/E 20.0 → 27.3 |
| HSAI | 67.89 → 56.25 (−11.6) | Value −5.9 | Value inputs that were blank now score badly |
| HUT | 63.50 → 51.96 (−11.5) | Growth −4.8 | Revenue growth 225.5% → −14.9% |
| KGX.DE | 59.60 → 49.62 (−10.0) | Value −4.6 | Not tradeable. Free cash flow yield went blank |
| TEM | 56.12 → 46.79 (−9.3) | Growth −4.7 | Revenue growth 36.1% → 23.1%; loss quarter now scored |
| NBIS | 65.79 → 56.54 (−9.3) | Growth −4.2 | Loss quarter now scored; forward earnings turned negative |

## Tier changes

35 up, 24 down. Category columns are points of Total Score. Names per tier, 09-18 → now: ✓✓✓ 0 → 2, ✓✓ 25 → 29, ✓ 131 → 129, ? 47 → 44, ✗ 11 → 12. Added since: ANT, LMND, SHOP, UPST. Removed: ATKR, ZS.

**Up**

| Ticker | Tier | Score | Value | Quality | Growth | AI | Momentum | Risk |
|---|---|---|---|---|---|---|---|---|
| ASML | ✓ → ✓✓ | 61.65 → 75.08 | +3.2 | +5.6 | +4.0 | +0.0 | +0.6 | +0.0 |
| KLIC | ✓ → ✓✓ | 60.47 → 71.61 | +7.9 | +0.2 | +4.4 | +0.0 | -1.4 | +0.0 |
| BESIY | ✓ → ✓✓ | 63.60 → 74.11 | +5.6 | +0.4 | +5.5 | +0.0 | -1.0 | +0.0 |
| MU | ✓✓ → ✓✓✓ | 78.42 → 88.64 | +5.1 | +1.6 | +3.5 | +0.0 | -0.8 | +0.8 |
| GEV | ✓ → ✓✓ | 61.53 → 70.75 | +5.9 | +2.2 | +3.5 | +0.0 | -2.4 | +0.0 |
| CMI | ✓ → ✓✓ | 61.42 → 70.37 | +3.6 | +0.6 | +5.8 | +0.0 | -1.0 | +0.0 |
| UCTT | ? → ✓ | 50.56 → 59.26 | +2.7 | -0.0 | +7.4 | +0.0 | -1.4 | +0.0 |
| NRG | ? → ✓ | 47.75 → 56.05 | +3.0 | +0.3 | +5.0 | +0.0 | +0.0 | +0.0 |
| SHAZ | ✗ → ? | 35.42 → 43.62 | -2.2 | +7.5 | +8.5 | +0.0 | -5.5 | +0.0 |
| NVT | ✓ → ✓✓ | 64.79 → 73.00 | +7.4 | -0.6 | +4.2 | +0.0 | -2.9 | +0.0 |
| 6324.T | ? → ✓ | 53.98 → 61.38 | +2.4 | +0.2 | +5.7 | +0.0 | -0.9 | +0.0 |
| P | ? → ✓ | 53.44 → 60.77 | +1.0 | -0.6 | +7.0 | +0.0 | +0.0 | +0.0 |
| OKLO | ✗ → ? | 37.68 → 44.67 | -4.5 | +6.4 | +6.5 | -1.0 | -0.5 | +0.0 |
| ETR | ? → ✓ | 51.19 → 58.13 | +2.5 | +1.1 | +2.2 | +1.0 | +0.0 | +0.0 |
| AAOI | ? → ✓ | 53.50 → 60.43 | +2.9 | +4.4 | +0.6 | +0.0 | -1.0 | +0.0 |
| LEU | ? → ✓ | 49.43 → 56.29 | +6.3 | -1.5 | +3.5 | -1.0 | -0.5 | +0.0 |
| COHU | ? → ✓ | 51.62 → 57.99 | +0.0 | +3.7 | +3.5 | +0.0 | -0.9 | +0.0 |
| WULF | ? → ✓ | 52.46 → 58.71 | +1.1 | -0.2 | +6.4 | +0.0 | -1.0 | +0.0 |
| WDC | ✓ → ✓✓ | 68.21 → 74.44 | +7.2 | +0.0 | +5.1 | -2.0 | -3.4 | -0.8 |
| MCHP | ? → ✓ | 50.76 → 56.76 | +2.1 | +2.1 | +2.9 | +0.0 | -1.0 | +0.0 |
| STX | ✓ → ✓✓ | 67.85 → 73.31 | +4.3 | +1.2 | +2.2 | +0.0 | -2.4 | +0.0 |
| ALGM | ? → ✓ | 50.38 → 55.67 | +2.8 | +1.2 | +2.8 | +0.0 | -1.4 | +0.0 |
| VST | ✓ → ✓✓ | 65.46 → 70.64 | +0.1 | +0.7 | +6.1 | -2.0 | +1.0 | -0.8 |
| MELE.BR | ? → ✓ | 51.92 → 56.92 | +1.3 | +2.4 | +2.2 | +0.0 | -1.0 | +0.0 |
| POWL | ✓ → ✓✓ | 66.70 → 71.58 | +6.7 | -0.8 | +5.0 | -4.0 | -3.5 | +1.5 |
| LRCX | ✓ → ✓✓ | 66.66 → 71.36 | +4.5 | -0.7 | +3.3 | +0.0 | -2.4 | +0.0 |
| NXPI | ? → ✓ | 53.59 → 57.77 | +0.3 | +0.8 | +3.1 | +0.0 | +0.0 | +0.0 |
| SNOW | ? → ✓ | 52.44 → 56.54 | +1.2 | +1.3 | -3.3 | +2.0 | +2.1 | +0.8 |
| ACLS | ? → ✓ | 51.52 → 55.12 | +0.4 | -1.6 | +5.8 | +0.0 | -1.0 | +0.0 |
| SO | ? → ✓ | 52.84 → 56.43 | +0.9 | +0.4 | +1.5 | +0.0 | +0.9 | +0.0 |
| CORZ | ? → ✓ | 53.04 → 55.96 | +1.8 | -0.0 | +2.1 | +0.0 | -1.0 | +0.0 |
| BSL.DE | ✓ → ✓✓ | 68.57 → 71.25 | +1.9 | +1.7 | +0.0 | +0.0 | -0.9 | +0.0 |
| APP | ✓ → ✓✓ | 69.50 → 71.65 | +0.5 | +0.6 | +0.0 | +1.0 | +0.0 | +0.0 |
| CARR | ? → ✓ | 54.79 → 56.36 | +1.0 | +0.5 | +1.5 | +0.0 | -1.4 | +0.0 |
| NVDA | ✓✓ → ✓✓✓ | 84.62 → 85.17 | +2.1 | -0.4 | +0.0 | +0.0 | +1.1 | -2.2 |

**Down**

| Ticker | Tier | Score | Value | Quality | Growth | AI | Momentum | Risk |
|---|---|---|---|---|---|---|---|---|
| HIVE | ✓ → ? | 63.38 → 45.21 | -4.4 | -4.2 | -8.5 | +0.0 | -1.0 | +0.0 |
| TE | ? → ✗ | 49.99 → 36.86 | -2.8 | -1.4 | -8.5 | +0.0 | -0.5 | +0.0 |
| EQT | ✓✓ → ✓ | 70.24 → 57.88 | -4.2 | -0.1 | -8.5 | +0.0 | +0.5 | +0.0 |
| MOD | ✓ → ? | 66.81 → 54.95 | -5.7 | -0.5 | -4.8 | +0.0 | -1.0 | +0.0 |
| HUT | ✓ → ? | 63.50 → 51.96 | -1.2 | -3.1 | -4.8 | +0.0 | -1.0 | -1.5 |
| KGX.DE | ✓ → ? | 59.60 → 49.62 | -4.6 | -1.8 | -3.0 | +0.0 | -0.5 | +0.0 |
| TEM | ✓ → ? | 56.12 → 46.79 | -2.0 | +0.9 | -4.7 | -2.0 | +0.0 | -1.5 |
| TLN | ✓ → ? | 62.71 → 54.33 | -2.8 | -1.2 | -4.4 | +0.0 | +0.0 | +0.0 |
| GMED | ✓✓ → ✓ | 76.57 → 69.07 | +0.1 | -0.6 | -5.0 | +0.0 | -2.0 | +0.0 |
| AMZN | ✓✓ → ✓ | 73.88 → 66.96 | -3.4 | -1.2 | -1.1 | +0.0 | -0.4 | -0.8 |
| IREN | ✓ → ? | 58.88 → 52.04 | -1.6 | -1.0 | -3.2 | +0.0 | -1.0 | +0.0 |
| WYFI | ✓ → ? | 55.08 → 48.38 | +1.2 | -3.0 | -4.0 | +0.0 | -1.0 | +0.0 |
| SWKS | ? → ✗ | 41.12 → 34.51 | -6.1 | -0.5 | +0.0 | +0.0 | +0.0 | +0.0 |
| MTZ | ✓ → ? | 60.45 → 54.17 | +1.5 | -2.5 | -4.2 | +0.0 | -1.0 | +0.0 |
| KTOS | ✓ → ? | 60.74 → 54.56 | -2.4 | -0.2 | -3.5 | +0.0 | +0.0 | +0.0 |
| AMKR | ✓ → ? | 60.95 → 54.93 | -1.3 | -1.5 | -2.2 | +0.0 | -1.0 | +0.0 |
| RRX | ✓ → ? | 58.84 → 53.19 | -2.2 | -1.5 | -1.5 | +0.0 | -0.5 | +0.0 |
| KN | ✓ → ? | 58.22 → 53.28 | -2.0 | -1.6 | -0.5 | +0.0 | -0.9 | +0.0 |
| ONDS | ✓ → ? | 58.32 → 53.68 | -1.4 | +1.5 | -4.2 | +0.0 | -0.5 | +0.0 |
| ISRG | ✓✓ → ✓ | 70.70 → 66.06 | -3.5 | +0.1 | -2.2 | +0.0 | +1.0 | +0.0 |
| GOOGL | ✓✓ → ✓ | 71.93 → 67.88 | -0.8 | -0.5 | -2.2 | +0.0 | -0.5 | +0.0 |
| UEC | ? → ✗ | 42.01 → 38.55 | -1.0 | +4.4 | -6.4 | +0.0 | -0.5 | +0.0 |
| ORCL | ✓✓ → ✓ | 71.17 → 68.88 | -1.8 | +0.2 | +0.0 | +0.0 | +0.0 | -0.8 |
| NTAP | ✓✓ → ✓ | 70.98 → 69.48 | -0.8 | -1.2 | +0.7 | +0.0 | -0.2 | +0.0 |

## Names to drop

Bottom tier (✗) on both 09-18 and now, and tradeable: **KEEL, NNE, NVTS, SMR, TSLA**. All five were also ✗ on 2026-08-07, the first day of the score history. PLUG is ✗ on both dates but was higher in August. 5347.TWO, HHUSF and 0981.HK are also ✗, but they are only comparison names.

**Recommendation: keep them.** They cost nothing, cannot enter, and removing a name shifts the percentile scores of its layer peers (rule 24).

## New names to consider

- **Cerebras (CBRS): worth scoring.** Q3 2026 revenue was $210.8M, +55%, with a $26.1B backlog and delays on its OpenAI capacity (company 8-K via web search: https://www.sec.gov/Archives/edgar/data/0002021728/000162828026073366/cbrsannouncesfinancialresu.htm). Tiger Global and Coatue opened positions in Q2 (`thirteenf-delta-plan-2026-08-28.md`, secondary sources).
- **Fermi (FRMI): can wait.** Reported as Situational Awareness's one new stock position in Q3 (https://stockhub.kr/en/insights/situational-13f-2026-q3, not checked against the filing).
- The fund's Q3 filing (2026-11-16) has not been processed. Third-party reports say its disclosed holdings fell from about $20.2B to $1.58B and that it sold all its Micron. If right, that is worth a proper look: run `/thirteenf-delta`.

## Fresh research (8-briefing limit)

The five holdings with no briefing in 30 days, then the next three names by rank. Each has a `per-stock/{T}/context-2026-12-13.md`. **No thesis break and no entry-hold event in any of the eight.**

| Ticker | What changed |
|---|---|
| **MU** | Reports 12-17: consensus $62.0B revenue and $38.28 EPS, against a $60–63B guide. Memory pricing is peaking: Bernstein downgraded 12-07, and contract-price gains are slowing. Construction of a Taiwan plant is reportedly largely halted by a labor dispute |
| **ANET** | Guides 2027 revenue up 38–40%, with AI about $7B. NVIDIA leads it narrowly in data-center Ethernet (20.3% vs 18.5%, IDC 3Q26) |
| **PLTR** | Net dollar retention rose to 165%. Peter Thiel bought about $122M of stock under a plan. German state police are leaving after 2027, and the UK health contract goes to re-tender in 2029 |
| **VRT** | Down 54% from its high while 2027 estimates rose: the multiple fell, not the earnings. It stopped publishing quarterly orders, so our thesis-break trigger can no longer be checked each quarter. A 2022 securities class action was missing from our notes |
| **EME** | Buying P1 Construction for cash (about 3% of revenue). Texas's grid audit passed 344 of 362 projects, but the governor-elect still promises a moratorium from 2027-01-19 |
| **APH** | AI is roughly 36% of sales. China holds about 37% of its long-lived assets, up from 29% |
| **ALAB** | One end customer was over 70% of 2025 revenue. Marvell says the UALink switch market is gone, though it sells the rival product. The capitulation flag fires: about 31 points of the 49% six-month fall match the sector |
| **STX** | Its largest customer is only about 14% of revenue. Toshiba is doubling data-center drive capacity by March 2028, which our notes missed |

**Skipped by the limit** (held or top 25, newest briefing over 30 days old): RDDT (10-29), NVT (10-30), APP (11-08), POWL (11-01). They stay with the weekly rating research.

**Considered, not proposed:** MU EPS revisions 5→4 (wait for Thursday's report); ANET moat 5→4 and ALAB moat 5→4 (no share loss shown); EME AI revenue 4→3 (rests on a search snippet, and FIX would need the same test); PLTR insiders 3→4 (the rubric treats plan trades as routine).

## Equal-weight benchmark

New roster of **29 names from 2026-12-14** (every tradeable-calendar name scoring 70+), replacing the 40-name June roster. History does not change.

- **Added (7):** ASML, BESIY, CMI, GEV, KLIC, NVT, POWL
- **Dropped (18):** ABBNY, ADSK, AMD, AMZN, AR, CIEN, CRM, DELL, EQT, EXE, GOOGL, KEYS, LSCC, MOD, PANW, RRC, WDAY, ZS
- **Left out on purpose:** 6861.T and BSL.DE score over 70, but the benchmark code silently ignores foreign listings (tested: 0 of 142 days matched).
- The chart series picks up the new roster at the next site refresh.

## Calibration

**Our graded forecasts have done worse than a coin flip so far, on too few results to conclude anything.** 24 forecasts are graded; the report itself says anything under 30 is noise.

| | Graded | Skill vs. base rate (above 0 is good) |
|---|---|---|
| All | 24 | −0.38 |
| Relative strength rating | 14 | −0.65 |
| Capitulation flag | 10 | −0.01 |

The relative-strength calls came out backwards: the five most confident "will outperform" calls were right once, and the five "will lag" calls were wrong four times. All 14 cover the same three months (2026-06-26 to 09-30), so one market reversal could explain all of it. Nothing was reweighted. If it still holds past 30 graded, decide whether to keep trusting that rating. Detail: `tracking/calibration-report.md`.

## Needs you

**Ten new rating proposals** (`tracking/rating-proposals.md`). Scores are for each change alone.

| Proposal | Why | Score | Tradable rank |
|---|---|---|---|
| **STX** customer risk 2→5 | Largest customer 14%, not the assumed 15–25%+ | 73.31 → 75.56 | 18 → **13, would re-enter** |
| **APH** AI revenue 3→4 | About 36% of sales; the 48% segment share is unconfirmed | 73.75 → 74.75 | 16 → **15, would enter** |
| **APH** insiders 3→5 | Director bought $1.29M on 2026-02-05 | 73.75 → 74.75 | 16 → **15, would enter** |
| **APH** EPS revisions 4→5 | 17 up, 0 down | 73.75 → 74.25 | 16 → 16 |
| **APH** geography 4→2 | China plants | 73.75 → 72.25 | 16 → 21 |
| **VRT** legal 5→3 | Pending 2022 class action | 76.97 → 75.47 | 10 → 12 |
| **ALAB** customer risk 2→1 | One customer over 70% | 73.70 → 72.95 | 17 → 20 |
| **ALAB** insiders 2→3 | Sales are routine | 73.70 → 74.20 | 17 → 16 |
| **MU** relative strength 3→4 | +8.2 points vs chip stocks | 88.64 → 89.14 | 1 → 1 |
| **PLTR** relative strength 4→5 | +33.4 points vs software | 76.84 → 77.34 | 11 → 10 |

- **Decide APH's four together:** combined, 74.75 and rank 15, so it would enter.
- **If all ten are approved:** STX re-enters, APH stays 16th, and WDC slips out of the top 15 but stays inside the hold band.
- **Decide STX alongside the open WDC customer-risk proposal.** They have similar figures, and that one suggested 4, not 5.
- **One question:** score Cerebras?
- No entry hold expires within 10 days (next: GOOGL, 2026-12-31).
- The site's stuck pull request, dgaraventa5/ai-stocks#462, is now closed, so that inbox item can be ticked off once a refresh succeeds.

Inbox: 26 open, 3 to decide first (APH, STX) — https://app.notion.com/p/41cb69da11c0817284b1cb6eb543c7f0

## Could not verify

- **Court dockets** for all eight names: the project's docket check is blocked by the privacy guard. Web searches found no new securities suits, which is weak evidence.
- **ALAB's 70%** and **STX's 14%** were read through a page summarizer, not word for word. **APH's 48%** is a search snippet. Check each before applying the rating.
- **VRT's class action** is confirmed as pending in the Q2 10-Q only; the Q3 legal note could not be read.
- **Known wording slips in two briefings:** VRT's says none of the last four briefings mentions the lawsuit, but only three were checked, and it marks a line as a snippet that the Q2 10-Q states directly. EME's calls Virginia its "top data-center market"; the source says "top market".
- Recent insider filings for MU, STX, ANET, ALAB and EME were read from trackers or not at all.

# Weekly News Scan — 2026-12-19

Scheduled Saturday run. Window 2026-12-11 → 2026-12-19. SEC: 58 filings from 194 names, 0 lookups failed, 22 names not on EDGAR. News backstop (Google News, 12-12 → 12-19): 32 names; META, NVDA and NVT were rate-limited on the first pass and all three succeeded on retry. Filings dated 12-11 that last week's scan read are not repeated.

**The scan's own PR (dgaraventa5/ai-stocks#491) was held by a test fault. The 2026-12-20 rating-research run landed this report, the news-log lines, the research queue and the capex update; the re-score and the 266 measured momentum changes described below were NOT landed and are left for the next weekly scan.** The site still shows scores from before this scan.

## Missing data (read first)

- **UEC, NNE**: revenue growth is blank because Yahoo's statements are a quarter behind (UEC to 07-31, NNE to 06-30). SEC's figures could not be used for NNE (they miss part of its cash flow). Both are ✗ and far from the portfolio.
- **No statement FCF, tradable names:** none. **EV/MW:** no stale flag printed.
- **Yahoo still serves "Operating Revenue" instead of "Total Revenue"** for 215 of 216 names. Handled since dgaraventa5/ai-stocks#464; no input was blanked by it.
- **Untradeable benchmarks (rule 30):** EPS growth blank for 9880.HK, 2590.HK, 2252.HK, 2498.HK and DRO.AX; no statement FCF for 6383.T, KGX.DE and DRO.AX; TOELY's 50-day trend is blank (last trade 10-07).
- **MU caught up:** the refresh now rests on the November quarter (ROIC 50.3 → 53.3, gross margin 80.7 → 84.6, FCF yield 6.4 → 10.0). Thursday's gap is closed.

## Step 0 — what I believed going in, and what changed

- Holdings as on file (`scripts/thesis_watch.py`): 25 names since the 12-15 change to a top-25 portfolio.
- **What the week adds:** money for AI data centers keeps getting raised at high prices, and customers are now sharing the bill. TeraWulf borrowed $5.25B at 10.25% with Anthropic paying 1.69 points of the coupon; Oracle sold about $10B of stock and $10B of notes in one quarter and ran free cash flow of −$24.4B; CoreWeave added a $4.3B loan; Sharon AI borrowed at 12.67%. Ciena's and Keysight's annual reports show the demand side is real: Ciena's backlog doubled to $10.9B and Keysight's orders rose 49%. AVGO's second trigger (financed demand that end customers cannot sustain) is the one this bears on; nothing this week fires it.

## ⚠️ Material events

News on held names that the daily watch logged (NVDA's New York probe and Senate hearing, MU results and 10-Q, AVGO 10-K, APP's Criteo offer and Nevada move, TSM's Texas fab, ASML and LRCX export bill, META's Michigan and four-state suits) is not repeated.

Held names, new this scan:
- **GEV**: quarterly dividend doubled to $1.00; CEO Scott Strazik also becomes chair on 2027-01-01. No new guidance ([company release, 12-15](https://www.gevernova.com/news/press-releases/ge-vernova-doubles-dividend-appoints-ceo-scott-strazik-chair-board)). Separately its score fell to rank 31 and an exit clock started (Portfolio pipeline).
- **META**: Florida subpoenaed Meta over its Muse AI agent, joining the Montana-led multistate probe (Reuters via The Star, 12-14). London's High Court dismissed Meta's challenge to how Ofcom sets Online Safety Act fees and fines; no fine is at issue (Reuters via WHBL, 12-18). The governance and legal rating is already at the floor of 1.

Not held:
- **ORCL** 📊: Q2 FY27 revenue $22.1B (+38%), cloud infrastructure $10.0B (+146%), RPO $638B. Capex $30.8B in the quarter, free cash flow −$24.4B. Raised $20B (about $10B of stock at $116.00, $10B of notes). FY27 capex guide $90–95B unchanged (8-K 2.02, 12-14).
- **WULF**: priced $5.25B of 10.250% secured notes due 2031 at 97.5 for the Hawesville, Kentucky campus leased to Anthropic for 20 years. Anthropic pays 1.6875 points of the coupon (8-K 8.01, 12-14 and 12-16).
- **CRWV**: $4.347B delayed-draw term loan at SOFR + 3.00%, due 2032, for one investment-grade customer contract; customer redacted (8-K 1.01, 12-14).
- **APLD**: closed the $1.49B 8.5% notes for the 150 MW Meta-leased building; $989.0M sits in escrow until an undefined "ESA Condition" (8-K 1.01, 12-14).
- **SHAZ**: up to $400M of GPU loans from Brookfield funds at a fixed 12.67%, 36 months (8-K 1.01, 12-18).
- **CIEN** (10-K, FY to 10-31): top customer 26% of revenue (18% a year ago), second 12%, top five 57% (50%). Backlog $10.9B from $5.0B; supplier commitments $6.6B from $2.1B. New $5.0B buyback. Queued for a concentration and balance-sheet rating review.
- **KEYS** (10-K, FY to 10-31): orders +49%, revenue +33%, backlog $3,560M, no 10% customer, China 17.5% of revenue. About 1.3 points of the 71.0% gross margin is tariff refunds.
- **STM**: second "multi-year, multi-billion USD" supply deal with AWS for lasers in AI optical links; Amazon gets a warrant for up to 13.6M shares at $40.7966. Also taking over Almae Technologies' laser business (6-Ks, 12-16).
- **FLEX**: Axiom Solutions spin-off set for 2027-01-04 (record date 12-21); Axiom raised $2.0B of convertible preferred and guides 2027 revenue to $20–21B from about $9.7B. New Flex CEO Michael Hartung and CFO Amy Schwetz after the spin (8-Ks, 12-14, 12-16, 12-18). Yahoo's market cap and statements need a check after 01-04 (rule 27).
- **GFS**: will build and run a new Fab 8.2 at Malta, New York, funded by a project company under a US-Japan initiative of up to $21B; GlobalFoundries puts in no capital (6-K, 12-14).
- **NVTS**: prepays up to $100M to X-FAB Texas for silicon carbide wafer capacity through 2035 (8-K 1.01, 12-15).
- **TE**: sold stock and warrants at $1.08 for about $80M gross; 148.6M warrant shares attached (8-K 1.01, 12-18).
- **SNPS**: chief accounting officer leaves 2027-01-04, CFO covers; buyback replenished to $2.5B (8-Ks, 12-14 and 12-17).
- **CORZ**: ERCOT classified its Texas loads: Pecos 300 MW plus 300 MW studied, Hunt 431 MW planned and under construction, Denton 297 MW plus 74 MW (8-K 7.01, 12-17). No total restated, so `capacity-mw.json` is unchanged. The same holds for WULF, CRWV, APLD and SHAZ: none of their filings gives a new MW figure.
- **SSII**: non-binding plan to invest about $108M over five years in a plant in Noida, subject to financing (8-K 8.01, 12-17).
- **PSIX**: Weichai (46% holder) named a new chairman, Junjie Lan (8-K 5.02, 12-14).
- **NBIS** (entry hold): Baird cut it to Neutral, target $200 → $110, on 2027 funding needs (Stocktwits, single source). **INTU** (entry hold): a divisional finance executive left to be Chime's CFO; not Intuit's CFO (Chime release, 12-15).

## 📊 Earnings refreshed

Every row was refreshed (objective inputs, 50-day trend, measured momentum, reverse DCF, `recalc --sync`). Average move since 12-15 is 1.1 points, larger than usual because this was the first full pass of measured momentum ratings (see Ratings changed this week).

| Ticker | Score 12-15 → 12-19 | What drove it |
|---|---|---|
| ORCL | 68.88 → 62.46 ⚠️ | Q2 FY27 inputs: FCF margin −40.0% → −55.5%, ROIC 8.4 → 7.5, gross margin 64.0 → 61.9; price up, so forward P/E 9.9 → 12.3 |
| MU | 87.5 (12-18) → 88.10 | November quarter now in the inputs; rank 1 |
| HPE | 65.73 → 70.23 ✓→✓✓ | Momentum: EPS revisions 2 → 5, relative strength 3 → 5 |
| SNPS | 63.20 → 67.01 | Momentum: relative strength 1 → 5 |
| PLAB | 58.22 → 53.88 ✓→? | Relative strength 5 → 2 |
| CIFR | 48.21 → 42.71 ⚠️ | Relative strength 5 → 1 |
| KEYS | 68.99 → 70.84 ✓→✓✓ | Cheaper against estimates; tradable rank 40 → 23 |
| GEV | 70.75 → 69.92 ✓✓→✓ | Price up 19% in a week made it more expensive (forward P/E 25.8 → 30.9) |

Other tier changes: **NVDA ✓✓ → ✓✓✓** (85.02). TT and RMBS ✓ → ✓✓. IRM, CARR, NRG, EQIX, SEI and ACLS ✓ → ? (all within 2.3 points of the line). Consensus for ORCL was not checked, so the 15%-surprise test is not done.

## 💼 Portfolio pipeline

- **No model event and no ticket.** Nothing entered or left. Automatic tickets are off (rule 37, 2026-11-20).
- **GEV: exit clock started today.** Tradable rank 31, below the exit rank of 28. The clock started inside the one-week pause after the 12-15 change to 25 names, so it cannot confirm before **2026-12-22**. If GEV is still below rank 28 on the first run on or after that date, it leaves.
- **Entries deferred (rule 35, research first):** KEYS (rank 23; briefing 173 days old) and CMI (rank 25; briefing 131 days old). Both are queued for a briefing. Neither takes a slot until then.
- **25 holdings**, 4% each. Lowest by tradable rank: POWL 22, TER 24, LRCX 27, GEV 31. NVDA's tier change moves no weight.
- **Thesis:** every holding has a three-sentence thesis.
- **Weekly mark** (12-11 → 12-18 closes, performance-series.json): **model +11.5%**, SMH +10.2%, QQQ +5.8%, SPY +3.5%, equal-weight universe +11.1%. Since 2026-05-26: model −12.4%, SMH −21.8%, QQQ −7.0%, SPY −2.3%, equal-weight universe +0.9%.

## 🩸 Capitulation flags

GEV checked, clean: P/S is at the 71st percentile of its own three-year range, not a trough. No forecast logged.

## Ratings changed this week

268 measured momentum changes, all applied by `momentum_ratings.py` (266 today, MU's two on 12-18). By dimension: EPS revisions (M1) 111, relative strength (M2) 120, insider activity (M3) 37. No other rating changed. Full list with ids: `tracking/rating-changes.jsonl`. To undo one, give me its id.

Holdings:

| Ticker | Change | Id |
|---|---|---|
| MU | M1 5 → 3, M2 4 → 3 | `2026-12-18:MU:M1`, `2026-12-18:MU:M2` |
| NVDA | M2 2 → 3 | `2026-12-19:NVDA:M2` |
| SNDK | M1 5 → 3 | `2026-12-19:SNDK:M1` |
| CRDO | M1 5 → 4 | `2026-12-19:CRDO:M1` |
| MSFT | M1 3 → 4 | `2026-12-19:MSFT:M1` |
| AVGO | M1 4 → 3, M2 3 → 5 | `2026-12-19:AVGO:M1`, `2026-12-19:AVGO:M2` |
| PLTR | M3 3 → 5 | `2026-12-19:PLTR:M3` |
| WDC | M1 5 → 3 | `2026-12-19:WDC:M1` |
| EME | M3 3 → 4 | `2026-12-19:EME:M3` |
| STX | M1 5 → 3 | `2026-12-19:STX:M1` |
| APP | M2 1 → 2 | `2026-12-19:APP:M2` |
| TER | M1 5 → 4 | `2026-12-19:TER:M1` |
| RDDT | M3 3 → 5 | `2026-12-19:RDDT:M3` |
| LRCX | M1 5 → 4 | `2026-12-19:LRCX:M1` |
| GEV | M1 4 → 5, M3 4 → 5 | `2026-12-19:GEV:M1`, `2026-12-19:GEV:M3` |

**Not applied, left for Dom (8):** each would change what the portfolio holds. CMI M1 5 → 2, M2 5 → 1, M3 3 → 4; TT M1 5 → 4, M2 3 → 2, M3 3 → 4; VST M1 4 → 3; LRCX M2 2 → 1 (held; 70.48 → about 69.98, rank 27 → 28 on its own).

## 🔬 Rating integrity

191 rated, 0 without research. **2 gate failures: KEYS and CMI**, which moved into the top 25 with briefings past 90 days; both queued. 7 of the 40 names in the 90-day rotation are overdue (stalest: KEYS, CMI, GOOGL, TT, CAMT, AAON, SYM). CIEN queued on its 10-K.

## 🧨 Thesis-break triggers

None fired. **Five holdings have no trigger written:** APH, LRCX, NVT, POWL, TER (they joined on 12-15).

## 🗓️ Inputs behind

29 names rest on Yahoo statements older than their latest earnings filing: UEC, NNE, AMAT, TER, PLAB, SNPS, AVGO, MRVL, CIEN, DELL, HPE, ORCL, CLSK, SNOW, CRM, KEYS, CRDO, P, CRWD, MDB, PATH, AMBA, ADI, ADBE, WDAY, ADSK, NTAP, SYM, AVAV. Holdings among them: AVGO, CRDO, TER. The refresh fills what it can from SEC data for these (it did for ORCL and AVAV), so "behind" here means Yahoo, not necessarily the score. NVDA and MU are no longer on the list. US-listed names that cannot be checked: CCJ, OKLO, GFS, POET, WYFI, ALNT. No lookup failed.

## 🏗️ Hyperscaler capex

One new quarter: ORCL, quarter to 11-30, $30.8B (10-Q acc. 0001193125-26-497485). FY27 guide $90–95B unchanged. Combined 2026-Q3 for the five is still $230.4B, +118% on 2025-Q3 (SEC filings via `hyperscaler_capex.py`).

## 🎯 Calibration

0 resolved, 0 need review. 1 due forecast could not be graded for the second week and stays open.

## 🩺 Run health

- **This run's merge is blocked by a test, not by data.** `tests/test_apply_ratings.py::test_a_change_that_would_move_the_portfolio_is_proposed_not_applied` takes the weakest holding (GEV) and expects that flooring its ratings changes the portfolio. GEV is already on an exit clock, so nothing changes and the test fails (1 failed, 1,175 passed). Every scheduled run will hit this until GEV leaves or the test is fixed. In the inbox.
- Daily watch: 5 of 5 this week (12-14 to 12-18). In the last 14 days 12-10 was missed and 12-11 ran late.
- `daily-refresh.yml`: 7 failed runs on 12-11 and 12-12, none since.
- Executor heartbeats fresh.

## Routine filings

CEG committee assignments for a new director; HSAI moved its shareholder meeting to 2027-01-15; EQIX $750M 6.300% notes due 2034; PPL $900M term loan at Louisville Gas and Electric; KN revolver extended to 2031; UMC NT$138.9B capital budget and a Xiamen subsidiary director change; SEI corrected pro forma statements for Omega; SWKS pro forma statements for the closed Qorvo merger; COHU two officers re-designated and prior corporate acts ratified; EXE, TT, KLAC and PLUG new directors; CCJ operating chief succession, CEO unchanged; CSCO annual meeting; ONTO analyst day notice; MOD merger-related pay steps; FIX finance chief pay (8-K/A); TSM director election.

Annual and quarterly reports filed, not read in full (outside holdings and the top 40): AMAT 10-K, HPE 10-K, PLAB 10-K, SNPS 10-K, ORCL 10-Q. AVGO 10-K and MU 10-Q were read by the daily watch.

## Needs you

- New this run: the 8 momentum changes above, and the test fault that parks this scan.
- Inbox summary and table: see `tracking/needs-dom.md` and https://app.notion.com/p/41cb69da11c0817284b1cb6eb543c7f0

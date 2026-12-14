# Weekly News Scan — 2026-12-13

Scheduled 12-12 run, done late on 12-13 (reasons under Run health). Window 2026-12-04 → 2026-12-13. SEC: 59 filings from 192 names, 0 lookups failed, 24 names not on EDGAR. News backstop (Google News, 12-05 → 12-13): 32 names; 6 were rate-limited on the first pass and all 6 succeeded on retry. Filings dated 12-04 were read in last week's scan.

## Missing data (read first)

- **Yahoo renamed its revenue line for almost every company.** It no longer serves "Total Revenue", only "Operating Revenue" (215 of 216 names). Unfixed, this would have blanked 3-year growth for about 30 names, including TSM. Fixed in dgaraventa5/ai-stocks#464, merged with Dom's approval before any score was written. After the fix, only AVGO's FCF margin moved for this reason among holdings: 36.99% → 44.22%.
- **UEC, NNE**: revenue growth is blank because Yahoo is a quarter behind. Both are ✗ and far from the portfolio.
- **EV/MW**: no stale flag printed.
- **Untradeable benchmarks (rule 30):** BESIY has no revenue line at all, so its 3-year growth is blank, and the blank lifted its score 66.1 → 74.1 (it never trades). EPS growth is blank for 9880.HK, 2590.HK, 2252.HK, 2498.HK and DRO.AX; no statement FCF for 6383.T, KGX.DE and DRO.AX; TOELY's 50-day trend is blank.

## Step 0 — what I believed going in, and what changed

- Holdings as on file (`scripts/thesis_watch.py`). STX left the portfolio on 12-09.
- **What the week adds:** AI data-center builders are paying more for money. CoreWeave sold $3.0B of stock and warrants, and Applied Digital borrowed at 8.5% and sold the notes at 95.6 cents on the dollar, on a building leased to Meta. NVIDIA's 10-Q warned of delays at such builders (daily watch, 12-13). No holding's thesis trigger depends on this directly, but AVGO's second trigger (financed demand that end customers cannot sustain) is the one to watch.

## ⚠️ Material events

News on held names (NVDA 10-Q and probes, META's UK and EU cases, ASML and the MATCH Act, AVGO results) was logged by the daily watch and is not repeated. None of the names below is held.

- **MOD**: Samsung Electronics agreed to buy Modexus (formerly Modine) for $267.35 a share in cash, about $14.5B, 87.5% above the 12-04 close. It needs a two-thirds holder vote, HSR and CFIUS; close expected mid-2027 (8-K 1.01, 12-09; premium from StockTitan).
- **CRWV**: $3.0B underwritten raise at $60.00, about 25% above the 12-04 close: 7M shares, 43M pre-funded warrants and 50M warrants struck at $95 (8-K 8.01, 12-09). CNBC names Jane Street as the buyer; the company does not. Stock $47.94 (12-04) → $40.75 (12-11).
- **APLD**: priced $1.49B of 8.5% secured notes due 2031 at 95.607% for a 150 MW building leased to a Meta subsidiary (8-K 8.01, 12-08).
- **GFS**: issuing 9.46M shares to the US Commerce Department at $31.6965, about $300M and 15% below the 12-08 close (6-K, 12-10). The filing gives no reason; the amount matches the $300M CHIPS photonics award finalized 12-09 (inference).
- **FLEX**: court approved the Axiom Solutions spin-off. Record date 12-21, distribution 2027-01-04. Yahoo's market cap and statements need a check after that date (rule 27) (8-K 8.01, 12-11).
- **AMD**: CTO Mark Papermaster also becomes President; data center chief Forrest Norrod retires 2027-09-16 and changes role now (8-K 5.02, 12-08).
- **CEG**: Daniel Eggers becomes President and COO on 2027-01-01; Joseph Dominguez stays CEO (8-K 5.02, 12-09).
- **SYM**: CTO James Kuffner stepped back; Teddy Ort took over 12-03 (8-K 5.02, 12-08).
- **LEU**: 2026 revenue guide raised to $500–550M from $450–500M; spending plan raised to $500–650M from $350–500M (8-K 7.01, 12-07).
- **D**: South Carolina settlement for the NextEra combination, $499M of customer benefits; state order due by 2027-01-29 (8-K 8.01, 12-09).
- **NXPI**: guarantees 40% of a Singapore government loan to its VSMC joint venture, about $480M maximum principal (8-K 2.03, 12-11).
- **ON**: closed the Ferric acquisition, about $600M cash plus up to $175M contingent (8-K 8.01, 12-07).
- **AAON**: new $400M buyback; the release still cites a material weakness in controls (8-K 8.01, 12-08).

## 📊 Earnings refreshed

Every row was refreshed (objective inputs, reverse DCF, `recalc --sync`). Average move since 12-05 is 0.5 points.

| Ticker | Score 12-05 → 12-13 | What drove it |
|---|---|---|
| SNPS | 70.93 → 63.20 ⚠️ ✓✓→✓ | Q4 revenue $2.612B, +16%; revenue growth input 42.4 → 15.9, EPS growth 125.1 → −63.9 (GAAP $0.84 vs $2.39; includes $149.3M restructuring) |
| AVAV | 52.18 → 59.06 ⚠️ ?→✓ | Q2 revenue $549.5M, +16%; back to profit from a loss a year ago; FY27 guide raised to $2.175–2.275B |
| PLAB | 64.05 → 58.22 ⚠️ | Q4 revenue +2.1%; gross margin 32.0% vs 35.0% a year ago; EPS growth 26.3 → −68.6 |
| CIEN | 67.46 → 69.54 | Q4 revenue $1.80B, +33%; EPS $1.89 missed about $2.08 on an inventory charge; FY27 guide $8.6B ±$0.2B; new $5B buyback; stock −11.6% on 12-10 |
| ADBE | 65.15 → 64.45 | Small Q4 beat, weak FY27 guide: revenue $27.9–28.1B vs about $29B expected, ARR growth about 3% vs about 8%. R5 is already 1 |
| AVGO | 78.93 → 78.70 | Q4 revenue +97% (briefed 12-09); FCF margin corrected to 44.22% |
| UEC | 42.90 → 38.55 ?→✗ | Revenue growth blank (gap above) |

Other tier changes: **NVDA ✓✓ → ✓✓✓** (84.49 → 85.17), because the price fell against its earnings; its governance and legal risk rating is already at the floor of 1. GEV and CMI ✓ → ✓✓. RMBS and KLAC ✓✓ → ✓. MOD ✓ → ? (59.59 → 54.95) as the bid made it expensive. 2498.HK ✓ → ?. Consensus for AVAV, SNPS, PLAB and UEC was not checked, so the 15%-surprise test is not done for them.

## 💼 Portfolio pipeline

- **No model event and no ticket.** Nothing entered or exited, no exit clock is running, `refresh_targets.py --check` is green. Automatic tickets are off (rule 37, 2026-11-20).
- **15 holdings** (tradable rank): MU, NVDA, SNDK, FIX, TSM, CRDO, MSFT, ANET, AVGO, VRT, PLTR, META, EME, ASML, WDC. NVDA's tier change moves no weight (equal weight, 6.67% each).
- **Near entry:** APH 16 (73.75), ALAB 17 (73.70), STX 18 (73.31), RDDT 19. Entry is rank 15, held by WDC at 74.44.
- **STX:** the 12-09 exit still has no sell ticket because automatic tickets are off. Already in the inbox.
- Layer 06 is 27% of the portfolio (no cap active). Every holding has a thesis and a thesis-break trigger.
- **Weekly mark** (12-04 → 12-11 closes, performance-series.json): **model −3.6%**, SMH −3.1%, QQQ −2.1%, SPY −3.1%, equal-weight universe −2.9%. Since 2026-05-26: model −21.6%, SMH −29.1%, QQQ −12.1%, SPY −5.5%, equal-weight universe −9.2%.

## 🔬 Rating integrity

191 rated, 0 without research, 0 gate failures (last week's TER and KLIC are fixed). 98 names are past 90 days, none held or in the top 25.

## 🧨 Thesis-break triggers

None fired.

## 🗓️ Inputs behind

29 names rest on Yahoo statements older than their latest earnings filing: NVDA, UEC, NNE, AMAT, TER, PLAB, SNPS, AVGO, MRVL, CIEN, DELL, HPE, CLSK, SNOW, CRM, KEYS, CRDO, P, CRWD, MDB, PATH, AMBA, ADI, ADBE, WDAY, ADSK, NTAP, SYM, AVAV. Holdings among them: NVDA, AVGO and CRDO. US-listed names that cannot be checked: CCJ, OKLO, GFS, POET, WYFI, ALNT. No lookup failed.

## 🏗️ Hyperscaler capex

No new quarters. Combined 2026-Q3 $230.4B, +118% on 2025-Q3 (SEC filings via `hyperscaler_capex.py`).

## 🎯 Calibration

3 resolved (REL_STRENGTH_1Q, 2026-08-31 → 2026-11-30): TLN 1 (+25.9% vs cohort −15.1%), RDDT 0 (−35.3% vs −9.4%), ISRG 1 (+13.8% vs −23.2%). 0 need review. 1 due forecast could not be graded and stays open.

## 🩺 Run health

- **Daily watch ran 3 of 5 weekdays** (12-07, 12-08, 12-09). 12-10 and 12-11 were missed; a catch-up ran 12-13. This weekly scan was due 12-12.
- **Cause:** the 12-09 run's pull request fell behind main and GitHub would not merge it, so later runs refused to start. Merging dgaraventa5/ai-stocks#464 makes runs update their branch first. Today's rating research also did not run.
- **Site refresh is stuck:** 12 of the last 40 `daily-refresh.yml` runs failed. The latest stop at "existing PR is DIRTY": dgaraventa5/ai-stocks#462 has merge conflicts. Site data is current through Friday 12-11; Monday's update will fail until that pull request is cleared.

## 🔴 Live pipeline

Heartbeat: **series** has had no successful local run for more than 3 days. Reconciliation skipped (scheduled run).

## Routine filings

COHR accounting chief resigned, CFO covers; PUMP new accounting chief; AEP finance role changes; BWXT CEO becomes chair in April 2027; JCI and PSIX director departures; PDYN CEO gave up a stock award; SWKS bonus plan; PANW, FN and MSFT annual votes; MPWR and MRVL dividends; MTZ closed $1.5B of notes (priced last week); PLAB $100M revolver; DLR guaranty for Teraco's South African loans; ONDS closed Aran Defense; UEC drill results; UMAC and SSII decks; HSAI meeting moved to 2027-01-15; ASX November revenue NT$95.0B, +61.6%; UMC bond buyback; TSM November revenue (daily watch); SPCX and TSLA merger talks ended (logged 12-07); HUBB, NEE, NRG and AMZN (last week's scan).

## New 13F activity

None since 12-05 from the seven funds. Situational Awareness's latest is 2026-11-16 and is still unprocessed.

## Could not verify

- CIEN's consensus guide figure (search snippet only) and the reason for GFS's share issue.
- UEC revenue and EPS (not in the release; 10-Q not read). Investor decks for APLD and LEU were not read.
- The 12-13 score history row was written before the revenue fix and is never rewritten, so AVGO shows 78.40 there against 78.70 now.
- Filings were read through a web reader, not the project's SEC client, which the privacy guard blocks for ad-hoc reads.

## Needs you

- **New this run: clear the stuck site pull request** (dgaraventa5/ai-stocks#462). Closing it should let the next refresh open a fresh one.
- Closed this run, both fixed by dgaraventa5/ai-stocks#464: AVGO's FCF margin, and preflight on branches behind main.
- No new rating proposals. KLIC M1, KLIC M2 and WDC M2 go stale after 2026-12-20. No entry holds expire within 10 days. No ticket, so no buys left off.
- Inbox: 15 open — https://app.notion.com/p/41cb69da11c0817284b1cb6eb543c7f0

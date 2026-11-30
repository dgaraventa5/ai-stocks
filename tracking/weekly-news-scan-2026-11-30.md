# Weekly News Scan — 2026-11-30

Attended run (Dom asked) replacing the missed 2026-11-28 scan. Window 2026-11-20 → 2026-11-30. SEC: 49 filings from 193 names, 0 lookups failed, 24 names not on EDGAR. News: 32 names, 0 failed. Unlogged filings were read as item text plus the opening of exhibit 99, not every full exhibit.

## Missing data (read first)

- **ZS, AMBA** — EPS YoY blank, data gap: Yahoo lacks the October quarter. Both 8-Ks show loss quarters (ZS −$27.4M vs −$11.6M, acc. 0001193125-26-470942; AMBA −$12.7M vs −$15.1M, acc. 0001193125-26-475716), which rule 15 scores −100. The blanks flatter both. Inbox asks recorded.
- **CLSK** (as-of 2026-06-30, 153 days) and **APLD** (2026-08-31, 91 days) — EV/MW stale.
- **Untradeable benchmarks (rule 30):** 9880.HK, 2590.HK, 2252.HK, 2498.HK, DRO.AX EPS YoY blank; 6383.T, KGX.DE, DRO.AX no statement FCF; TOELY 50DMA blank (last trade 2026-10-07).

## ⚠️ Material events

Held-name news (ASML MATCH Act, TSM Section 301, NVDA, META) was logged by today's daily watch; not repeated. No new held-name filing beyond it.

- **CRWD / ZS** — CrowdStrike to acquire Zscaler, all stock, about $43.9B (8-K 1.01, 11-23). Neither held (tradable ranks 98 and 81).
- **DELL** — FQ3 revenue $54.9B (+103%), AI backlog $132.3B, FY27 guide $192.0B → $202.0B (8-K 2.02, 11-24).
- **AMBA** — FQ4 revenue guide $70–75M against FQ3 $115.2M (8-K 2.02, 11-24).
- **APLD** — 150 MW, 18-year hyperscaler lease (about $5.4B base term); Series G commitment raised to $2.5B (8-K, 11-24).
- **CORZ** — $1.125B bridge loan, $925M drawn (8-K, 11-30).
- **TEM** — $385M term loan and $115M revolver from Ares for Personalis (8-K, 11-25).
- **VPG** — $200M at-the-market program (8-K, 11-27).

## 📊 Earnings refreshed

Every row refreshed. Before → after (total):

| Ticker | Score | Note |
|---|---|---|
| WDAY | 69.18 → 63.29 ⚠️ | EPS YoY 177.2 → −6 (Yahoo); Value −12.9, Growth −23.3 |
| ZS | 60.15 → 63.50 | flattered by the blank EPS cell |
| ADI | 63.11 → 65.61 | revenue +42% |
| HPE | 64.85 → 66.10 | GAAP GM −210 bps QoQ |
| CRWD | 59.94 → 60.33 | Yahoo statements behind |
| SYM | 63.77 → 64.18 | Yahoo statements behind |
| ADSK | 67.03 → 65.90 | revenue +17% |
| AMBA | 42.52 → 44.14 | blank EPS cell |
| DELL | 68.65 → 68.65 | Yahoo statements behind; 📊 /earnings-update candidate |
| CLSK | 45.29 → 43.79 | Yahoo statements behind |

Over 5 points: WDAY, and 2498.HK (50.28 → 57.17, benchmark). Tier changes: LITE and AAON ✓✓ → ✓, AMKR ✓ → ?, 2498.HK ? → ✓. Surprise against consensus and the TTM-vs-MRQ check were not run.

## 💼 Portfolio pipeline

- **No model event in this run, no ticket** (automatic tickets off). AMZN exited earlier today (PR 406).
- **Exit clocks:** ALAB (rank 21) and NVT (rank 19), both since 2026-11-30; they can confirm on the first run from 2026-12-01. **STX recovered to rank 18 and its clock cleared.**
- Near entry: RDDT 16, APH 17 by tradable rank (entry is 15).
- Layer 06 is 28% of the portfolio (no layer cap active). Every portfolio name has a thesis.
- **Weekly mark** (11-20 → 11-30 closes, performance-series.json): model +12.3%, SMH +12.3%, QQQ +8.2%, SPY +6.3%, equal-weight universe +11.1%. Since 2026-05-26: model −18.4%, SMH −25.4%, QQQ −9.7%, equal-weight universe −7.7%.
- **Process note:** `recalc --sync` ran once early with `--no-reweight` (a help flag was ignored and the sync ran); it was re-run after the reverse-DCF refresh. Today's score-history rows are from the pre-refresh model event, because the panel keeps one set per date.

## 🩸 Capitulation flags

- **ALAB** fires: P/S at the 7.8th percentile of its 3-year range, revenue +153.7% vs a 149.7% median. A forecast was already open. NVT is clean.

## 🔬 Rating integrity

192 rated; 0 ungated; **gate failures (top 25, briefing past 90 days): KEYS, KLIC, TER**; 93 stale.

## 🧨 Thesis-break triggers

None seen to fire in the filings and headlines read. **NVT has no trigger** (open ask).

## 🗓️ Inputs behind

15 behind: NVDA, AMAT, TER (since 10-28), DELL, HPE, CLSK, KEYS, P, CRWD, AMBA, ADI, ZS, WDAY, ADSK, SYM. NOT CHECKABLE, US-listed: OKLO, NNE, GFS, WYFI (the full list is 44 names, mostly foreign filers).

## 🏗️ Hyperscaler capex

No new quarters. Combined 2026-Q3 $230.4B, +118% on 2025-Q3 (SEC filings).

## 🎯 Calibration

0 due, 0 needs review.

## 🩺 Run health

- Daily watch missed 11-20 and 11-23 to 11-27 (11-26 was Thanksgiving; run_health counts it). Weekly scan missed 11-28. Rating research missed 11-22 and 11-29. The checkout sat on a merged feature branch from 11-21 to 11-30, which makes preflight refuse.
- daily-refresh.yml: 0 failures in the last 40 runs.

## 🔴 Live pipeline

No halt flag. **Heartbeat stale (>3 days): series, recon, execute, ticket_gen.** The last log lines are network and Robinhood connection failures. Reconciliation skipped.

## Routine filings

AMD bylaws; COHR, ORCL, WDC, LITE votes; ARM CEO contract to 2033; KEYS officer pay; QCOM executive awards; LEU investor day 12-07; SHAZ indenture amendment; NXPI €1B notes and dividend; NVTS $5M patent purchase; DUK Indiana rate case; HUT derivative settlement; HSAI index inclusion and share-count notices; STM buybacks; TSEM vote; TSM dividend and month-end 6-Ks; ONDS letter; TTMI severance; APLD slides.

## New 13F activity

None in the window. SALP Q2 and Q3 remain unprocessed (run /thirteenf-delta).

## Could not verify

- Consensus surprises for this week's reporters.
- JPMorgan's ASML 2028 figure and the November tariff details (search did not surface the originals).
- P1 Construction price (undisclosed; EMCOR deal announced 11-13).

## Needs Dom

- New: ZS and AMBA EPS blanks, APLD MW refresh, ZS merger handling, executor heartbeat.
- The Notion inbox shows about 65 older rows as Open that the repo inbox no longer counts; needs a cleanup.
- Inbox: 11 open — https://app.notion.com/p/41cb69da11c0817284b1cb6eb543c7f0
- Notion page: https://app.notion.com/p/428b69da11c0818d81a9eb8a893ba2e1

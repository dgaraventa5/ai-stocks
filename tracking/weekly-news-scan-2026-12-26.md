# Weekly News Scan — 2026-12-26

Scheduled Saturday run. Window 2026-12-18 → 2026-12-26. SEC: 35 filings from 194 names, 0 lookups failed, 22 names not on EDGAR. News backstop (Google News, 12-19 → 12-26): 33 names, 0 failed. The nine filings dated 12-18 were read by last week's scan or the daily watch and are not repeated.

This is the first full re-score to land since 12-13. Last week's was parked by a test fault, fixed in dgaraventa5/ai-stocks#501.

## Missing data (read first)

- **UEC, NNE**: revenue growth is blank because Yahoo's statements are a quarter behind (UEC to 07-31, NNE to 06-30). There is no lasting way to enter a filed growth figure by hand (the next refresh overwrites it). Both are far from the portfolio.
- **No statement FCF, tradable names:** none. **EV/MW:** no stale flag.
- **Yahoo serves "Operating Revenue" instead of "Total Revenue"** for 215 of 216 names. Already handled; no input was blanked by it.
- **Untradeable benchmarks (rule 30):** EPS growth blank for 9880.HK, 2590.HK, 2252.HK, 2498.HK and DRO.AX; no statement FCF for 6383.T, KGX.DE and DRO.AX; TOELY's 50-day trend is blank (last trade 10-07).

## Step 0 — what I believed going in, and what changed

- Holdings as on file (`scripts/thesis_watch.py`): 26 names going in, the top 25 plus ANT.
- **What the week adds:** power for data centers got scarcer and more expensive, while weaker AI-cloud builders are being squeezed. PJM's auction cleared at the price cap and 16.3 GW short; Amazon locked up a whole nuclear plant for 20 years. WhiteFiber cut its cloud outlook, blaming tight credit and regulation. The largest open risk for the chip holdings is the export bill, which was still unsigned in everything I found.

## ⚠️ Material events

Held names. News the daily watch logged this week (NVDA's downgrade to AA-, interim team and SpaceX concentration story; ASML on the export bill; META's Dutch glasses ban; CRDO's COO move; the Megaspeed charges) is not repeated.
- **Export bill (NVDA, ASML, LRCX, ALAB, others):** passed Congress 12-21. The President said on 12-24 he will sign it. One site's headline says it was signed, but the page could not be opened and nothing else supports it, so this scan treats it as **not law**. No rating changed.
- **ALAB**: fell 8.2% on 12-22 after the bill passed. Its Scorpio switch could fall under the bill's interconnect limit depending on how Commerce reads it; no ruling exists ([The Inference, 12-26](https://theinference.org/article/trump-will-sign-the-chip-bill-and-astera-s-8-fall-priced-a-definition-commerce-has-not-written), one secondary source).

Not held:
- **VST**: 20-year deal to sell Amazon 1,872 MW from the Beaver Valley nuclear plant, starting 2027-01-01 and full by 2029-01-01. Amazon also funds a study of a 960 MW small-reactor project there; no investment decision. No price given ([8-K 7.01, 12-21](https://www.sec.gov/Archives/edgar/data/1692819/000114036126048913/ef20088225_8k.htm)). Queued for a briefing because it bears on two ratings and VST ranks just outside the top 25.
- **TT**: buying Baltimore Aircoil, a cooling-tower maker, for $6.75B in cash (16.3x its FY27 estimated EBITDA, net of tax benefits). Baltimore Aircoil expects about $1.8B of FY27 revenue, up about 50%, 61% of it from data centers. Close expected late Q2 2027, antitrust review pending ([8-K 1.01/7.01, 12-21](https://www.sec.gov/Archives/edgar/data/1466258/000162828026080525/tt-20261219.htm)). Queued; its briefing is 187 days old.
- **WYFI**: expects cloud contract value "materially below previously disclosed amounts" and full-deployment cloud revenue "substantially below" earlier guidance, citing tighter credit and regulation. It also filed a $500M shelf, including a $200M at-the-market stock program ([8-K 8.01, 12-23](https://www.sec.gov/Archives/edgar/data/2042022/000121390026132512/ea0316414-8k_whitefiber.htm)). The day before, it drew a $200M loan at SOFR + 6.00% (8-K 2.03, 12-22). Queued.
- **CEG, VST, NRG**: PJM's 2029/30 capacity auction cleared at the $337.83/MW-day cap. Cleared: CEG 18,625 MW, VST 12,529 MW, NRG 6,203 MW (8-Ks 8.01, 12-22 and 12-23). PJM fell 16,313 MW short of its reliability requirement ([Utility Dive](https://www.utilitydive.com/news/pjm-auction-falls-16-gw-short-of-reliability-requirement-prices-hit-cap-ag/886687/), search summary).
- **CORZ**: drew the last $200.0M; its $1.125B bridge loan is fully used (8-K 2.03, 12-21).
- **BTDR**: refiled its 2023–2025 accounts under US GAAP. About $336.5M is outstanding on affiliate loans at 9.0% plus a reference rate (6-K, 12-23).
- **ALNT**: buying Micronix USA for cash and stock, new shares 1–2% of those outstanding, close expected 2027-01-01 (8-K 3.02, 12-21).
- **HOOD**: CEO granted 20.75M performance shares that vest only at stock prices from $278 to $834 plus financial goals (8-K 5.02, 12-23).
- **VPG**: new CFO, Benjamin Phillips, from 2027-03-01 (8-K 5.02, 12-23).
- **BWXT**: finished its $500M buyback and authorized $375M more (8-K 8.01, 12-22).

## 📊 Earnings refreshed

No watchlist name with an SEC filing reported results this week. Every row was refreshed anyway. Average move since the 12-24 scores is 1.15 points, mostly from the first full pass of measured momentum ratings to land.

| Ticker | Score 12-24 → 12-26 | What drove it |
|---|---|---|
| ORCL | 68.88 → 62.79 ⚠️ | November-quarter inputs: FCF −$43.2B over 12 months, ROIC 8.4 → 7.5 |
| CCJ | 62.13 → 56.96 ⚠️ | EPS revisions 4 → 2, relative strength 2 → 1; FCF margin 30.9 → 10.3 |
| PLAB | 58.22 → 53.88 ✓→? | Relative strength |
| SNPS | 63.20 → 67.03 | Relative strength |
| HPE | 65.73 → 69.23 | EPS revisions 2 → 5 |
| MU | 87.49 → 87.75 | November quarter now in the inputs; rank 1 |

Other tier changes: **NVDA ✓✓ → ✓✓✓** (85.02). **GEV ✓✓ → ✓** (69.42). VST ✓✓ → ✓. LITE, TT and CAMT ✓ → ✓✓. TLN ? → ✓. EQIX, ACLS, NRG, IRM and CARR ✓ → ?.

## 💼 Portfolio pipeline

- **KEYS entered** at tradable rank 20 (score 72.30). It was blocked last week by an old briefing; the 12-20 one cleared it. The model now holds 27 names at about 3.7% each. No ticket was written: automatic tickets are off, so the live account does not change.
- **GEV: exit clock started today.** Tradable rank 32, below the exit rank of 28. It can confirm on the next portfolio run dated 2026-12-27 or later, which could be tomorrow's research run. Two momentum upgrades for GEV were held back for Dom because they would change the holdings.
- **Entry deferred:** CMI (rank 24), held until 2027-02-12 for its November guidance cut.
- **Closest to the exit line:** LRCX is tradable rank 28, the last rank that is safe. TER is 25.
- **Weekly mark** (12-18 → 12-24 closes, performance-series.json): **model −1.9%**, SMH −4.4%, QQQ +0.6%, SPY +1.8%, equal-weight universe −1.7%. Since 2026-05-26: model −14.1%, SMH −25.3%, QQQ −6.4%, SPY −0.6%, equal-weight universe −0.8%.
- KEYS has its three-sentence thesis; every holding now has one.

## 🩸 Capitulation flags

GEV checked, clean: price-to-sales is at the 70th percentile of its own three-year range. No forecast logged.

## Ratings changed this week

**273 changes.** To undo one, give me its id.

- **269 measured momentum changes today**, applied by `momentum_ratings.py`: EPS revisions (M1) 110, relative strength (M2) 120, insider activity (M3) 39. This is the pass that last week's held PR lost. Full list with ids: `tracking/rating-changes.jsonl`.
- **4 from filings on 12-20**, by the rating-research run: CIEN customer concentration 4 → 3 (`2026-12-20:CIEN:R1`) and AI buildout tie 4 → 5 (`2026-12-20:CIEN:D5`); KEYS customer concentration 4 → 5 (`2026-12-20:KEYS:R1`) and balance sheet 4 → 5 (`2026-12-20:KEYS:R3`).

Holdings changed today:

| Ticker | Change | Id |
|---|---|---|
| GEV | M1 4 → 5 | `2026-12-26:GEV:M1` |
| NVDA | M2 2 → 3 | `2026-12-26:NVDA:M2` |
| AVGO | M1 4 → 3, M2 3 → 5 | `2026-12-26:AVGO:M1`, `2026-12-26:AVGO:M2` |
| MSFT | M1 3 → 4 | `2026-12-26:MSFT:M1` |
| META | M2 4 → 5 | `2026-12-26:META:M2` |
| PLTR | M3 3 → 5 | `2026-12-26:PLTR:M3` |
| RDDT | M3 3 → 5 | `2026-12-26:RDDT:M3` |
| EME | M3 3 → 4 | `2026-12-26:EME:M3` |
| APP | M2 1 → 2 | `2026-12-26:APP:M2` |
| CRDO | M1 5 → 4 | `2026-12-26:CRDO:M1` |
| ASML | M2 4 → 3 | `2026-12-26:ASML:M2` |
| LRCX | M1 5 → 4, M2 2 → 1 | `2026-12-26:LRCX:M1`, `2026-12-26:LRCX:M2` |
| TER | M1 5 → 4, M2 2 → 1 | `2026-12-26:TER:M1`, `2026-12-26:TER:M2` |
| SNDK | M1 5 → 3 | `2026-12-26:SNDK:M1` |
| STX | M1 5 → 3 | `2026-12-26:STX:M1` |
| WDC | M1 5 → 3 | `2026-12-26:WDC:M1` |

**Held back for Dom (7):** GEV M2 1 → 2 and M3 4 → 5; CMI M1 5 → 2 and M2 5 → 1; TT M2 3 → 2; HPE M2 3 → 5; RMBS M2 1 → 4. Each would change what the portfolio holds.

## 🔬 Rating integrity

191 rated, 0 gate failures. Overdue in the 90-day rotation: TT, CAMT, AAON, SYM, DELL. Queued today: TT, VST, WYFI.

## 🧨 Thesis-break triggers

None fired. Drafts, marked as awaiting Dom's review, were written for APH, KEYS, LRCX, NVT, POWL and TER. **ANT has none:** Claude is made by Anthropic and did not draft one.

## 🗓️ Inputs behind

31 names rest on Yahoo statements older than their latest earnings filing: MU, NVDA, UEC, NNE, AMAT, TER, PLAB, SNPS, AVGO, MRVL, CIEN, DELL, HPE, ORCL, CLSK, SNOW, CRM, KEYS, CRDO, P, CRWD, MDB, PATH, AMBA, ADI, ADBE, WDAY, ADSK, NTAP, SYM, AVAV. SEC data filled the newer quarter for some, including MU, NVDA, ORCL and KEYS, so "behind" describes Yahoo, not always the score. US-listed names that cannot be checked: CCJ, OKLO, GFS, POET, WYFI, ALNT. No lookup failed.

## 🏗️ Hyperscaler capex

No new quarter filed. Combined 2026-Q3 for the five is $230.4B, +118% on 2025-Q3 (SEC filings via `hyperscaler_capex.py`). All five were read.

## 🎯 Calibration

0 resolved, 0 need review. One due forecast (SNPS, due 12-03) is still open. The likely reason is that one of its 27 peers, TOELY, stopped trading on 10-07; by design the grader waits 30 days for missing prices, so it should grade without TOELY after 2027-01-02.

## 🩺 Run health

Daily watch: 5 of 5 this week (12-21 to 12-25). No scheduled run missed in the last 14 days; 12-11 and 12-12 ran late. `daily-refresh.yml`: 0 failures in the last 40 runs. Executor heartbeats fresh. Account reconciliation skipped, as always in scheduled runs.

## Routine filings

STM closed its PICadvanced purchase; MTZ's lead independent director retires 12-31; CRWD and AR deferred-pay plans; KEEL separation terms for its former general counsel; KTOS small resale registration; SSII paid its CEO $500,000 of back salary in stock; HIVE joined the Russell 2000 and 3000; ARM holds a 2027-01-14 vote on a pay policy that includes a retention package for its CEO; HSAI 2027-01-15 meeting papers on a supply agreement with a related party; TSM monthly report. TT also filed the full purchase agreement (8-K/A, not read in full).

Annual and quarterly reports: only MU's 10-Q, read by the daily watch on 12-18. No new 13F filings from the seven funds followed.

## Could not verify

Whether the export bill has been signed; its text and effective dates. VST's contract price. The cause of WYFI's price move after its filing.

## Needs you

- **GEV first:** two held-back momentum changes (relative strength 1 → 2, insider activity 4 → 5), each worth +0.5 points. Approving both puts GEV at about 70.4, roughly rank 28 and just inside the line, which would push LRCX to about 29. They matter only if decided before the exit confirms.
- Five more held-back momentum changes: CMI (2), TT, HPE, RMBS. Each would change what the portfolio holds.
- Review the six draft triggers and set one for ANT.
- Inbox: 15 open, 9 to decide first. Table: https://app.notion.com/p/41cb69da11c0817284b1cb6eb543c7f0

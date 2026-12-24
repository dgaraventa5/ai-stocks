# CLAUDE.md

This file is read by Claude Code on every session. It encodes the conventions, data sources, and rules for the AI Supply Chain Research project.

## Project purpose

A systematic, repeatable equity research process for AI infrastructure stocks. The Aschenbrenner "Situational Awareness" thesis is the macro view; this project executes the bottoms-up work to identify and track investable names across the supply chain.

The goal is **not** to chase ideas from 13F filings or social media. The goal is to do enough first-principles work to develop independent conviction.

## Folder structure (memorize this)

```
AI-Supply-Chain/
  00-master/
    ai_supply_chain_research_map.md   # Supply chain layer map, 100+ tickers
    ai_supply_chain_scoring.xlsx      # Scoring spreadsheet (Watchlist tab)
    portfolio.xlsx                    # Current positions + sizing
  01-power-generation/                # Per-layer thematic notes
  02-grid-equipment/
  03-data-centers/
  04-semi-equipment/
  05-fabs/
  06-silicon/
  07-optical-networking/
  08-servers/
  09-cloud/
  10-applications/
  per-stock/
    {TICKER}/
      thesis.md
      financials.xlsx
      filings/                        # 10-K, 10-Q, 8-K PDFs
      transcripts/                    # Earnings call transcripts
      catalysts-watchlist.md
      news-log.md
  tracking/
    weekly-news-scan-{YYYY-MM-DD}.md
    quarterly-rescore-{YYYY}-Q{N}.md
    13f-tracking.xlsx
    hyperscaler-capex.xlsx
  templates/
    per-stock-template.md
    quarterly-update-checklist.md
  site/                               # Friend-facing static site (see §Portfolio site)
  tests/                              # pytest suite (site exporter)
  CLAUDE.md                           # This file
```

## Data sources (in priority order)

1. **SEC EDGAR** (https://data.sec.gov, https://www.sec.gov/edgar) — primary source of truth for filings. Use User-Agent header `Dom Researcher dom@example.com` (replace with real email). Rate limit: 10 req/sec max, throttle with `time.sleep(0.1)`.
2. **yfinance Python library** — fundamentals, market data. Install if missing: `pip install yfinance`. Has occasional rate limits and incomplete data on small-caps. **Known trap (fixed 2026-06-12):** `info.freeCashflow` is Yahoo's *levered* FCF estimate and does not reconcile to the cash-flow statements (printed NVDA's 47% TTM FCF margin as 18%). All FCF inputs must use statement-based TTM OCF − |capex| via `batch_score.statement_fcf()`. **Amended 2026-11-20:** one calculation (`scripts/fcf_source.py`) feeds FCF yield, FCF margin and EV/FCF: four consecutive quarters, else the latest fiscal year (flagged), else blank (flagged). The info field is no longer used at all (DLR's "positive" FCF yield was that estimate; its statement FCF is negative). A missing objective input is now written blank and flagged, never kept from an older refresh.
   **SEC fallback (2026-11-20):** when Yahoo's quarterly statements lag `info['mostRecentQuarter']` or miss an input, `scripts/sec_statements.py` runs the same calculation (ROIC, FCF yield/margin, EV/FCF, EPS YoY gap, missing debt/cash, rev 3y CAGR) on SEC companyfacts, Q4 derived as FY − 9M. SEC is used only when its period is newer than Yahoo's (or Yahoo has none) AND it reproduces Yahoo's figure for Yahoo's own period: companyfacts omits company-specific concepts (SHAZ's GPU capex), so an unreconciled newer number is refused, flagged, and Yahoo kept. Every SEC value is a `SEC:` line in the refresh flags. us-gaap 10-Q/10-K filers only; IFRS, 6-K and foreign local listings stay on Yahoo. SEC ROIC uses GAAP operating income (Yahoo's line adds back special charges), within the reconciliation tolerance.
   **Filing overrides (2026-11-21, Dom):** when Yahoo misreads a filing and SEC companyfacts cannot help yet (first case: ANT's IPO, no 10-Q), `00-master/filing-overrides.json` holds the filing's ROIC, gross margin, FCF margin and ND/EBITDA, plus the inputs for FCF yield and EV/FCF, which are recomputed at the current market cap each run (`scripts/filing_overrides.py`, read by `refresh_objective_inputs.py` and `refresh_reverse_dcf.py`). An entry applies only while Yahoo's latest quarter is the entry's `period_end`. When a newer quarter is reported, Yahoo's values flow through flagged FILING OVERRIDE EXPIRED: check them against the new filing, then update or remove the entry. Every replaced value is flagged with what Yahoo would have written.
3. **Company IR pages** — earnings calls, investor presentations. Fall back to motleyfool.com if IR doesn't publish transcripts.
4. **FRED** (https://fred.stlouisfed.org) — macro/rates/electricity data.
5. **EIA** (https://www.eia.gov) — energy and electricity data.
6. **13f.info** — pre-parsed 13F holdings.

**Do not use** paid sources (Bloomberg, FactSet, LSEG, FMP paid tier) — this project is free-tools-only.

**Remote/cloud sessions (egress allowlist):** sandboxed environments must allowlist
`data.sec.gov`, `www.sec.gov`, `efts.sec.gov`, `query1.finance.yahoo.com`,
`query2.finance.yahoo.com`, `fc.yahoo.com`, `guce.yahoo.com`, `consent.yahoo.com`
(or `*.sec.gov` + `*.yahoo.com`). Without these, the 8-K scan and all yfinance
refreshes fail — the 2026-06-12 scan had to be re-run locally for this reason.
If blocked, complete what runs locally, flag the gap, and do not fabricate data.

**Branching discipline (added 2026-08-04 after the L11/exit-clock merge collision):**
every session — local or cloud — must branch from **origin/main** (fetch first),
never from a local `main` that may be stale or unpushed. Work that lands on local
`main` without an immediate push is how two "rule 26"s and a three-file binary
merge conflict happened: parallel sessions each believed they were on main. If a
push is blocked (sandbox egress, permission classifier), leave the work on its
feature branch and flag it — do not park it on local main.

## Scoring system reference

The scoring spreadsheet at `00-master/ai_supply_chain_scoring.xlsx` has 5 sheets:
- README
- Weights (category weights, sum to 100%)
- Methodology (threshold bands for converting raw metrics to 0-100 scores)
- Watchlist (the working sheet — one row per stock)
- Rating Audit (append-only log of all subjective rating decisions)

Six categories, current weights (reweighted 2026-05-25):
- Value 20%, Quality 20%, Growth 15%, AI Thesis 20%, Momentum 10%, Risk 15%

Value category includes 5 metrics: Forward P/E, EV/EBITDA, FCF Yield %, P/S, and PEG Ratio (Fwd P/E ÷ EPS Growth %). PEG was added 2026-05-25 to penalize stocks that are expensive relative to their growth rate.

Momentum category includes 4 metrics: three subjective 1-5 ratings (EPS Revisions, Relative Strength, Insider Activity) plus one objective metric, "50DMA %" — the share of the last 120 trading days with close > 50-day SMA, added 2026-06-09 (see rule 11).

Previous weights (pre-2026-05-25): Value 15%, Quality 20%, Growth 15%, AI Thesis 30%, Momentum 10%, Risk 10%. Reweight rationale: within an AI-only watchlist, AI Thesis at 30% was circular (every name was selected for AI exposure). Higher Value and Risk weights better serve capital allocation decisions vs. pure triage.

Each stock gets a Total Score (0-100) and Tier:
- 85-100 → ✓✓✓ (top tier)
- 70-84 → ✓✓ (strong)
- 55-69 → ✓ (average)
- 40-54 → ? (below average)
- 0-39 → ✗ (avoid)

## Subjective rating workflow

For any subjective rating, follow the rubric at `/templates/rating-rubric-and-workflow.md`. The collaboration model:

1. Claude proposes ratings with rationale + source citation + confidence level (Low/Medium/High)
2. Dom accepts, overrides, or flags for discussion
3. Divergences get discussed — those are the high-value part
4. Final ratings + rationale get appended to the Rating Audit Log sheet of the scoring spreadsheet

**Key principles surfaced during BE rating session (2026-05-17):**
- Apply the same standards to insiders as we apply to our own portfolio decisions. Post-rally diversification is rational behavior, not bearish signal.
- Empirical research shows insider BUYING predicts returns reliably; insider SELLING is ambiguous. Weight these asymmetrically.
- The audit trail (rationale + source + date) is non-negotiable. Without it, future-Dom can't debug past-Dom's judgment.
- Disagreement between Claude and Dom is the productive part. If Claude is just rubber-stamping Dom's intuitions (or vice versa), the process isn't catching anything.

## Operating rules (must follow)

### 1. Cite every numeric claim
Every revenue, margin, capex, or growth number must reference a specific source: filing type + date + section, or URL. Example: "Gross margin 38% (10-Q Q1 2026, p.12)" — not "Gross margin 38%."

### 2. Follow the subjective rating process
When scoring or rescoring stocks, make sure to follow the outlined process above for us to collaborate on the subjective columns.

### 3. Flag, don't assume
If data is missing, ambiguous, or contradicts another source, flag it explicitly in your output. Don't paper over gaps. Acceptable: "Could not find FCF yield because TTM cash flow data is incomplete on yfinance for this ticker." Unacceptable: silently using a guess.

### 4. Prefer formulas over hardcoded values in Excel
When updating any .xlsx file, calculated cells must be Excel formulas, not Python-computed values pasted in. This keeps the workbook live when source data changes.

### 5. Don't recommend trades (amended 2026-08-09 for the execution pipeline)
This project produces research, not trade recommendations. You can identify high-scoring opportunities, flag thesis changes, and surface contradictions. The decision to buy, hold, or sell is mine.

**Amendment (agentic-execution spec §G):** the project now also produces
*executable trade tickets* for the Robinhood Agentic account — generated
mechanically by `scripts/generate_trade_ticket.py` from the model's own rules
(rank selection, inverse-vol sizing, exit clocks). A ticket is the model's
output, not Claude's discretionary advice; buy/hold/sell authority is
unchanged (the model decides, Dom executes). Claude still doesn't recommend
discretionary trades outside the system.

### 6. Update the news log, not just the thesis
For every material development on a ticker, append to `/per-stock/{TICKER}/news-log.md` with date + source + 1-line summary. The thesis only changes when the development materially affects an existing section.

### 7. Keep transcripts as markdown, not PDF
Earnings call transcripts go in `/per-stock/{TICKER}/transcripts/Q{N}-{YYYY}.md` as markdown. Easier to grep, easier to diff against prior quarter.

### 8. Don't drift the methodology
The scoring band thresholds in `ai_supply_chain_scoring.xlsx` Methodology tab are calibrated. Don't modify them as part of a routine task — propose changes explicitly and require my approval.

### 9. Earnings-triggered objective refresh (added 2026-05-26)

**Context:** During the MU review, stale objective inputs (gross margin, FCF margin, ROIC) caused a 14-point scoring error and a full tier miss (#23 → #4). The data was 2 months stale after a quarter where fundamentals shifted dramatically. Quarterly rescores are too infrequent for high-momentum names.

**Rule:** When any watchlist name reports quarterly earnings, refresh its objective inputs within one week. Priority order:

1. **Immediate (within 1 session):** Any name that beats/misses revenue or EPS estimates by >15%, OR where gross margin moves >500bps sequentially. These are the names where staleness costs the most.
2. **Within 1 week:** All other watchlist names that reported earnings.
3. **Exception:** If `/earnings-update` is run on the name, the objective refresh is already included — don't duplicate.

**Primary enforcement:** The `/weekly-scan` skill (Step 6) now includes earnings-triggered refresh as a built-in step. Any 8-K with Item 2.02 (quarterly results) triggers an objective input refresh in the same pass. This is the expected catch-all — `/earnings-update` handles deep single-name processing, but the weekly scan ensures nothing slips through even if `/earnings-update` wasn't run.

**How to refresh:** The weekly scan refreshes every Watchlist name every week (2026-11-20; the 8-K Item 2.02 trigger alone left ~30 names on an old quarter: 6-K filers, foreign local listings, companies not filing results under 2.02, and Yahoo lag at refresh time). Between scans, pull yfinance data and update the Watchlist row. For a scripted objective-only refresh of a set of names, use `/refresh-objective
<portfolio|all|TICKERS>` (dry-run first) — it refreshes every objective input,
guards the deliberate-blank conventions, and leaves subjective ratings untouched.
For fast-ramp names where TTM averages understate the current business (e.g., 4 quarters spanning a margin ramp), note the MRQ values in the context briefing so the TTM limitation is visible.

**TTM limitation (known issue):** yfinance provides TTM (trailing twelve months) data. For companies with rapidly improving fundamentals, TTM averages include lower quarters and systematically understate the current run-rate. This biases scores DOWN for high-momentum names — exactly the ones where staleness matters most. When TTM and MRQ diverge by >10 points on any quality metric, flag it in the per-stock context file. We may eventually want an MRQ-adjusted scoring option, but for now the TTM approach maintains cross-name comparability.

### 10. Layer 10 SaaS: EV/FCF replaces EV/EBITDA (added 2026-05-26)

**Context:** yfinance GAAP EBITDA for high-SBC SaaS names is near-zero or negative (SBC at 15-25% of revenue crushes GAAP operating income). This produced scores like EV/EBITDA = 2,184x for DDOG, dragging it down an entire tier on a garbage input. The metric provided zero differentiation across the entire Layer 10 cohort — all scored 5 (minimum).

**Rule:** For Layer 10 (Models, Software & Applications) names, the EV/EBITDA column in the Watchlist tab contains **EV/FCF** instead, scored on SaaS-calibrated bands:

| EV/FCF | Score |
|---|---|
| ≤20 | 100 |
| ≤30 | 90 |
| ≤40 | 75 |
| ≤55 | 60 |
| ≤75 | 45 |
| ≤100 | 30 |
| >100 | 15 |

**Why EV/FCF:** FCF is a real cash number (not adjusted by non-GAAP games), preserves the EV-based leverage signal that's the point of the metric, and yfinance provides the inputs. SBC dilution hits shareholders through share count, not through cash outflow, so FCF isn't distorted the way EBITDA is.

**Current Layer 10 names affected:** PLTR, SNOW, NOW, CRM, DDOG, CRWD, MDB, PATH, TEM. When adding new Layer 10 names, use EV/FCF with these bands. The column header in the spreadsheet still says "EV/EBITDA" — for Layer 10 names, read it as EV/FCF.

**Implementation note (2026-06-12):** the EV/FCF *values* were written on 2026-05-26 but the SaaS *bands* above were never implemented — Excel formulas and `recalc_watchlist.py` kept applying standard EV/EBITDA bands to EV/FCF values until the 2026-06-12 fix (`rebuild_watchlist_formulas.py`). Same fix also repaired formula row-reference drift on 106 rows caused by openpyxl row deletions (openpyxl `delete_rows` does NOT rewrite formula references — **always run `python3 scripts/rebuild_watchlist_formulas.py` after any structural row change to the Watchlist**).

### 11. Momentum: objective 50DMA % metric (added 2026-06-09)

**Context:** Momentum was the only category with zero objective inputs — three subjective 1-5 ratings with no defined measurement procedure. External feedback (reviewed 2026-06-09) suggested several momentum additions; this one was adopted because it objectifies trend consistency cheaply from free data. (Declined from the same review: P/B, operating margin, volume confirmation, institutional ownership delta, analyst PT upgrades — see Rating Audit 2026-06-09 entry.)

**Metric:** "50DMA %" (Watchlist col AC) = % of the last 120 trading days where close > 50-day SMA, from yfinance price history. Distinguishes consistent uptrends from one-gap bounces. Bands: ≥85→100, ≥70→90, ≥55→75, ≥40→60, ≥25→40, <25→20. Momentum Score averages the three subjective ratings (×20) with this banded score.

**How to refresh:** `python3 scripts/momentum_50dma.py` (all names) or with ticker args for a subset. Refresh alongside any objective input refresh (rule 9) and at quarterly rescores. Names with <60 days of price history are flagged and left blank (the Momentum average just skips them). Frontier-lab IPO exception: rule 40.

**Companion change (same review):** FCF conversion (TTM FCF ÷ TTM net income) was added to `/refresh-context` as a qualitative red-flag check — NOT a scored metric, because it misfires on high-SBC names (flatters them) and heavy-capex names (penalizes investment). See refresh-context.md Step 2b for the conditional flag definition.

### 12. Subjective-rating refresh discipline + thesis gate (added 2026-06-10)

**Context:** The 2026-06-10 Layer 1 directness re-rating found that names carried high AI-Thesis ratings with `thesis.md` files that were the untouched template — ratings assigned by sub-layer pattern-match, never backed by per-name research (123 of 136 rated names had no populated thesis). This is the same failure that hit Layer 2 in May (see [[feedback_per_name_research]]). Objective inputs have an earnings-triggered refresh (rule 9); subjective ratings had **no trigger and no gate**, so they were set once in a batch and frozen. Root cause: a ranking system is self-consistent but not self-correcting — uniform bias across a cohort cancels out of the sort order and is invisible to relative ranking. Only an absolute standard, applied from outside, exposes it.

**The gate (hard):** A watchlist name may not be trusted to carry subjective AI/Momentum/Risk ratings unless it is research-backed — defined as a populated `thesis.md` **or** a `context-{YYYY-MM-DD}.md` briefing within the staleness window. Enforced by `scripts/audit_rating_integrity.py`, which exits nonzero on any gate violation. Run it before trusting a scoring pass; `/score-stock` and batch scoring should treat a gate violation as "research first, then rate."

**Amendment 2026-11-02 (Dom-approved): the window is enforced where the model trades.** The script had accepted a briefing of any age. A held or top-25 name whose only research is a briefing past 90 days now fails the gate; every other expired name is reported as EXPIRED without failing it, and `--stalest` puts the failing names first. If the held / top-25 lookup fails, `--summary` and the full report exit nonzero as UNCHECKED (`--stalest` just loses the ordering).

**Amendment 2026-12-14 (Dom-approved): the 90-day clock covers holdings and the
top 40 tradable ranks.** Four briefings a week cannot keep 190 names inside 90
days; 125 were overdue. Every other name is refreshed when it reports earnings,
and gets a briefing when something material queues it
(`audit_rating_integrity.py --queue {T} --why "..."`). The gate is unchanged.
This replaces trigger 2 and the biweekly routine below.

**Refresh triggers (subjective ratings):**
1. **On earnings** — when a rated name reports, re-examine its D-dimensions in the same pass as the rule-9 objective refresh. A beat/miss or a new customer/PPA/contract often moves D1/D2/D5.
2. **Rolling staleness** — no rated name should go >90 days without a research-backed review. `audit_rating_integrity.py` flags STALE names; the scheduled routine (below) feeds the stalest into `/refresh-context` on rotation.
3. **Absolute-lens stress test** — periodically test a *whole layer* against one external standard (e.g. the "directness" lens that drove the Layer 1 re-rate). This is the only thing that catches uniform bias, so it must be done deliberately, not left to relative ranking.

**Enforcement (so the refreshes actually happen — not just the logic):**
- **Weekly:** `/weekly-scan` Step 8 runs the integrity audit and surfaces gate + stale names.
- **Biweekly (scheduled):** a cloud routine runs `audit_rating_integrity.py --stalest` and then `/refresh-context` on the stalest rated names by layer rotation, writing fresh briefings for a collaborative rating session. The routine does the research legwork; rating changes stay in the human loop.
- **Quarterly:** `/rescore-quarterly` does a full pass and should fail loudly on any gate violation.

### 13. Layer 9 capacity cohort: EV/MW replaces EV/EBITDA (added 2026-06-12, approved by Dom)

**Context:** The SALP Q1 2026 13F stress test showed the entire bitcoin-miner-pivot/neocloud cohort scoring 7.5–21 on Value with zero differentiation — all five Value metrics are income-statement-derived, but this cohort's value object is secured power capacity (gigawatts of interconnection + powered land) against current GAAP losses. Same floor-pinning failure that drove rule 10. The cohort cells held garbage anyway (negative EV/EBITDA like −1,430 for NBIS).

**Rule:** For the Layer 9 capacity cohort — sub-layers containing "Bitcoin" or "Neocloud" (hyperscalers excluded) — the EV/EBITDA column contains **EV per secured gross MW** ($M/MW), scored: ≤2→100, ≤4→90, ≤6→75, ≤9→60, ≤12→45, ≤18→30, >18→15. Band anchor: ~$9–10M per gross MW AI-datacenter replacement cost (facility + power, excl. IT gear) sits at the 45/60 boundary — paying replacement scores mid, sub-half-replacement scores high.

**MW data:** `00-master/capacity-mw.json` — secured gross MW (energized + committed/under-construction; speculative pipeline excluded) with per-name basis, as-of date, source, and confidence. Critical-IT-load-only disclosures convert ×1.25 (flagged). Refresh alongside rule-9 earnings refreshes and quarterly rescores — a stale MW denominator is as bad as a stale margin. Disclosure bases vary by company (gross vs IT load, secured definitions); the json's `basis` field records each interpretation — read it before trusting cross-name comparisons.

**Division of labor (deliberate):** EV/MW measures *price per unit of capacity*; whether that capacity ever converts to AI revenue is the AI Thesis category's job (e.g., CLSK scores well on EV/MW but its 1.8 GW has zero AI/HPC contracts — its low AI Thesis score carries that information). Don't fold conversion probability into the Value metric.

**Current cohort:** CRWV, NBIS, APLD, IREN, CORZ, CIFR, CLSK, BTDR, HUT, KEEL, RIOT, WULF.

### 14. Expectations red-flag in /refresh-context (added 2026-06-12, approved by Dom)

The rubric has no "what's priced in" input — Value bands are absolute and Momentum rewards relative strength, so Total Score peaks where consensus is most crowded (5 of SALP's 6 biggest Q1 2026 put targets were our top-6 names). Counterweight: `/refresh-context` Step 2c runs `python3 scripts/expectations_flag.py {TICKER}` — flags P/S ≥90th percentile of own 3-year range combined with revenue growth below its 3-year median (peak multiple, decelerating growth). **Qualitative red flag for the context briefing, NOT a scored metric** — see refresh-context.md Step 2c for interpretation discipline. Script self-skips honestly on foreign filers and unmapped XBRL revenue tags.

### 15. EPS YoY: blank when one-time-dominated (added 2026-06-12, approved by Dom)

GAAP EPS YoY scores garbage when the change is dominated by disclosed non-operating items (divestiture gains, fair-value swings, large tax one-offs) — GEV's +1,768% from the ~$4.5B Prolec gain would have scored 100 on a divestiture. **Rule:** blank the EPS YoY input when a briefing/filing documents that the YoY change is non-operating-dominated; Growth then averages the revenue metrics. Applied on documented per-name evidence (cite the item in the Rating Audit), NOT mechanically on magnitude — a big operational number off a small base (e.g., SEI +303%) stays. Same garbage-input principle as the negative-EBITDA blanking convention and rules 10/13.

**Rulings persist and expire (added 2026-09-08, approved by Dom):** every rule-15
ruling — a blank OR an ex-item value substituted for the GAAP figure — is
recorded in `00-master/eps-yoy-overrides.json` (ticker → `quarter_end`,
`value` null|number, `basis`, `source`, `ruled`, `audit_row`) in the same
session that writes the Rating Audit row. `refresh_objective_inputs.py`
applies the ruling on every refresh while yfinance's most-recent quarter
matches `quarter_end`, and once the next print lands it withholds the cell and
flags the entry STALE for a fresh ruling. This closes the three failures seen
2026-06-17 → 2026-09-08: rulings silently overwritten by the mechanical
refresh (WDAY/ADSK), blanks that never expired (PANW/SNOW/CRWD/ZS), and a
sub-300% garbage value written without a ruling (CRM +86.9% on a $2.6B
investment gain). A STALE flag means "re-rule", never "keep". The 300%
withhold stays as the safety net for names with no entry. PEG follows the
cell automatically. Spec: `docs/superpowers/specs/2026-09-08-eps-yoy-override-design.md`.

**Amendment 2026-11-20 (Dom-approved): always write the reported number; this
replaces the rulings above.** The refresh writes Yahoo's reported EPS growth
for the latest quarter every time: no 300% withhold, no rulings, no
keep-prior. A cell is blank only when there is no number: a loss in either
quarter (growth from or to a loss has no meaningful %, and Yahoo gives none)
or a data gap, flagged "BLANK, data gap". When Yahoo's figure is missing,
`scripts/eps_growth.py` computes it from statement net income (Yahoo's own
measure) if both quarters are present. Why: the score bands cap at +40%, so an
extreme figure scores the same as a normal strong one, and a wrong one-off
moves a total score 2-4 points for one quarter. The safeguard cost more: it
left old-quarter values and unexplained blanks in live scores (57 cells with
no ruling on 2026-11-20) and a queue of rulings for Dom. `eps-yoy-overrides.json`
is kept as history; nothing reads it. A one-off that distorts a name near the
portfolio line belongs in that name's briefing, not in a held-back cell. The
first paragraph's "blank when one-time-dominated" no longer applies.

**Amendment 2026-11-20, later the same day (Dom): loss quarters and negative
EBITDA are scored, not blanked.** A blank drops the metric from its
category's average, which flattered weak companies (their worst metric
disappeared). Stand-in values, written by the refresh and flagged:
- EPS YoY: a loss this quarter → -100 (bottom band); a loss a year ago and a
  profit now → +100 (top band). From `scripts/eps_growth.py`.
- ND/EBITDA with EBITDA ≤ 0: net debt → 99 (worst band); net cash → 0 (best
  band, as for profitable net-cash names). From `batch_score.compute_inputs`.
These replace the negative-EBITDA blanking convention. Blank now means only
a data gap (Yahoo has no figure), which is flagged.

### 16. Risk: R5 Disruption Risk dimension (added 2026-06-17, approved by Dom)

**Context:** R1–R4 (customer concentration, geography, balance sheet, regulatory) measure whether earnings are *safe now*, not whether the *revenue model survives*. This let beaten-down application-SaaS names (down 40–67% on genuine agentic-AI disruption fears) still score ✓✓ — Value rises as price falls (20% weight) while the disruption thesis had nowhere to land (moat is only 1 of 5 AI-Thesis dims → ≤1.6pt swing). Surfaced in the 2026-06-17 QQQ-coverage batch (WDAY): a value-quality screen rewards a falling quality name *because* it is falling. R5 gives terminal-value/business-model durability a home.

**Rule:** The Risk category now averages **five** dimensions — R1–R4 plus **R5 Disruption Risk** (Watchlist col **AL / 38**, appended after Tier so Risk Score/TOTAL/Tier indices don't shift). Risk weight unchanged at 15%. Inverted like R1–R4: **5 = most durable / lowest disruption risk.** Bands:
- **5** — no credible AI/structural disruption to the core revenue model in ~5yr (physical infra, power, fabs, semis equip, HDD, networking, cloud compute). **Default for all non-Layer-10 names.**
- **4** — durable; AI net-neutral/tailwind or threatens only a peripheral line (security software — AI expands attack surface; consumption-priced data/observability; AI-native beneficiaries).
- **3** — contested but a structural moat (file format, regulatory, data, ecosystem) resists core disruption.
- **2** — core pricing model/workflow is a direct agentic-AI target; durability in question, no active erosion yet (or a durable sub-segment offsets).
- **1** — AI-native tools / the model layer can directly produce the core output or fully automate the workflow, **and** active erosion is visible (price concession, funnel/share loss).

**Scope:** Only Layer 10 (Models, Software & Applications) carries sub-5 R5; everything else defaults to 5. Refresh R5 alongside subjective-rating reviews (rule 12), applying the absolute-lens stress test across the *whole* Layer-10 cohort (not relative ranking). **Deliberate asymmetry:** because the default is the max (5), R5 mostly *rewards durability* (lifts the non-exposed field slightly) and penalizes only the genuinely-exposed cohort.

**Implementation:** R5 at col 38; `rebuild_watchlist_formulas.py` RISK template averages `AE:AH + AL`; `recalc_watchlist.py` `risk_inputs` includes col 38. **Run `rebuild_watchlist_formulas.py` after any structural row change still applies** (rule 10 note). The recalc-vs-Excel blank-handling divergence (recalc sums available category parts without renormalizing; Excel blanks TOTAL if any category is empty) is unchanged.

### 17. Forecast calibration loop (added 2026-06-26, approved by Dom)

**Context:** Subjective ratings (AI-Thesis, Momentum, Risk R1–R5) are implicit predictions, assigned and frozen but never graded against what happened. A ranking system can't see its own uniform bias (rule 12); calibration is the external absolute standard that can.

**Rule:** Selected ratings are logged as falsifiable, dated forecasts with a frozen, mechanical resolution rule in `tracking/forecasts.jsonl` — a **single append-only snapshot log** (creation appends an `open` snapshot; resolution appends a new snapshot of the same `id`; lines are never edited; the current state of an `id` is its last snapshot). Forecasts are resolved on schedule and graded with Brier score, the Murphy REL/RES/UNC decomposition, Brier Skill Score vs. the base rate, and a reliability diagram.

**Guarantees (do not weaken — treat like the site privacy gate):** `created_date`, `ticker`, `layer`, `dimension`, `rating_value`, `template`, `probability`, `resolution_date`, and `resolution_rule` are immutable (a changed mind is a *new* forecast); `created_date` is set to today at log time so backdating is impossible; the resolver consumes only post-`created_date` data (no look-ahead); ambiguous resolutions go to `needs_review`, never guessed (rule 3); every resolution carries a cited evidence string (rule 1).

**Boundary:** calibration is diagnostic — it does **not** feed back into the Total Score or category weights, adds **no** Watchlist columns, uses **no** paid data, and is **not** surfaced on the friend-facing site. A dimension proving to be noise is a human decision ("stop trusting it / investigate"), never an automatic reweight (the overfitting trap flagged in prior reviews).

**Cadence & scripts:** `/weekly-scan` runs `scripts/resolve_forecasts.py` (resolve due); `/rescore-quarterly` runs `scripts/calibration_report.py` (regenerate `tracking/calibration-report.md`). Seed/log forecasts with `scripts/log_forecast.py`. Core logic: `forecast_store.py` (the log), `forecast_cohorts.py` (frozen peer basket), `forecast_resolvers.py` (template registry), `forecast_metrics.py` (Brier/Murphy/BSS).

**Rollout:** Phase 1 = `REL_STRENGTH_1Q` on portfolio names (frozen layer-cohort EW basket; SMH fallback for thin layers). Phase 2 adds `EARNINGS_REACTION` + full watchlist + rating-time forecasts. Phase 3 adds the fundamental templates. Switch rating→probability defaults from the §4 priors to empirically-learned per-bucket hit rates once each dimension has ~30 resolved forecasts.

### 18. Targets sheet has one writer: refresh_targets.py (added 2026-06-29)

`00-master/portfolio.xlsx` `Targets` is written ONLY by `scripts/refresh_targets.py`.
Never hand-edit scores/tiers into it — that bypass left MU showing ✓✓✓ at a stale
✓✓-band weight (a ✓✓✓ name below a ✓✓ name) because weights and the model never
moved. After any rescore that could change a held name's tier, run
`python3 scripts/refresh_targets.py` (it re-weights + logs a model event iff
membership OR a held tier changed; within-tier drift freezes the snapshot, no churn).
`--resize` forces a re-weight. The score-monotonicity gate
(`tests/test_portfolio_sizing.py::test_targets_weights_monotonic`) fails the build on
any inversion. See spec 2026-06-29-tier-crossing-rebalance-design.md.

### 19. Foreign filers: convert to a common currency, never mix (added 2026-07-02, approved by Dom)

**Context:** A foreign company trading as a US ADR (price in USD) but reporting
financials in a local currency (TSM/UMC in TWD) produced garbage on every
market-cap-based ratio — P/S, EV/EBITDA, FCF-yield divide a USD numerator by a
local-currency denominator, off by the FX rate. The old convention just *blanked*
them, which hid how expensive names like TSM were (fixing it dropped TSM ✓✓✓→✓✓).
yfinance's ADR `enterpriseValue` is itself corrupt, so FX-converting the ADR fields
is unreliable.

**Rule:** Whenever a name's price currency differs from its financial-reporting
currency (`info['currency'] != info['financialCurrency']`), put numerator and
denominator in the **same** currency before computing P/S, EV/EBITDA, FCF-yield.
`scripts/adr_currency.py` does this inside `compute_inputs`:
- **Preferred (mapped US ADRs):** take the ratios from the company's LOCAL listing,
  where trading == reporting currency and yfinance's ratios are clean (US-ADR
  market caps are corrupt, so the local listing is more accurate). Map = `ADR_LOCAL`
  (TSM→2330.TW, UMC→2303.TW); extend it for new US ADRs.
- **General (any other foreign listing):** convert the market cap into the financial
  currency by exchange rate (`fx_rate`, via yfinance `{from}{to}=X`), compute
  EV = market cap + debt − cash (NOT the corrupt yfinance EV), and recompute the
  three ratios (`ratios_via_fx`). No per-name mapping — works for foreign primary
  listings (e.g. SMIC 0981.HK, HKD-trade / USD-report).
- Detection is **`trading != financial`**, NOT "financial != USD" (which wrongly
  blanks a clean same-currency foreign name like Vanguard 5347.TWO). Blank only when
  conversion is impossible (no FX rate). Skips Layer-10/9 (col F is EV/FCF or EV/MW).

Ratios are dimensionless once currency-consistent, so they compare apples-to-apples
across the whole watchlist regardless of reporting currency. Gross/FCF margins,
ND/EBITDA, growth %s and forward P/E are already currency-neutral and untouched.
Foreign filers still lack SEC Form-4 (M3 = flagged default) and `expectations_flag.py`
self-skips (no us-gaap XBRL). Refresh with `/refresh-objective` after adding to `ADR_LOCAL`.

### 20. P1 cohort-relative scoring is LIVE (added 2026-07-02, approved by Dom)

The six style-biased metrics — **EV/EBITDA, FCF-yield, P/S** (Value) and **ROIC,
gross margin, FCF margin** (Quality) — are scored as a **percentile rank within
the name's top-level-layer cohort** (§5-2 hybrid), NOT against absolute bands. A
cohort with <8 non-null values for a metric falls back to that metric's absolute
band (min-cohort-size guard, `cohort_percentile.cohort_metric_scores`). Col F
(EV/*) stays absolute for Layer 9 (mixed EV/EBITDA + EV/MW) and percentiles EV/FCF
for Layer 10. Everything else — ND/EBITDA, Fwd P/E, PEG, Growth, and all
subjective dims — is unchanged (absolute / subjective).

**Why:** absolute margin/ROIC bands measured "has an asset-light business model,"
not within-peer merit — software/silicon auto-maxed them (silicon+software vs
capital-heavy mean-Quality gap was **+28**; now **+6**). Before/after:
`docs/superpowers/plans/2026-07-02-p1-before-after-report.md`.

**Engine:** `recalc_watchlist.recalc(mode='percentile')` is the LIVE default and
the single source of truth for every consumer (`export_site_data`,
`refresh_targets`). `mode='absolute'` reproduces the pre-P1 scores. Tier bands
(85/70/55/40) and portfolio entry/exit (74.5/73.0) were reviewed and **held
unchanged** — the overall score scale barely compressed. *[Correction
2026-08-02: the live sheet params were actually 76/74.5 at the time — the
2026-06-18 concentration experiment (commit `923d87f`); this parenthetical
quoted the code seed-defaults, not the sheet. Reverted to 74.5/73.0 on
2026-08-02 (Dom); the Sizing Rules sheet is authoritative — see rule 26.]*

**Sheet:** the cohort-relative Value Score (col J) and Quality Score (col O) can't
be per-row Excel formulas, so they are **recalc-maintained VALUES** written by
`python3 scripts/recalc_watchlist.py --sync` (TOTAL/Tier stay formulas that
reference J/O). **After `rebuild_watchlist_formulas.py` (which restores absolute
formulas in J/O) OR any objective-input refresh, re-run `--sync`.** Deliberate
rule-4 exception for cohort-relative scoring (same garbage-input-family reasoning
as rules 10/13).

### 21. P2 reverse-DCF mispricing metric in Value (added 2026-07-02, approved by Dom)

Value now averages a **6th sub-metric** (§5-3): a reverse-DCF mispricing score
targeting finding F1 (reward *mispricing*, not just *quality*). For each name,
implied FCF growth is solved from its **EV/FCF** multiple (a fixed 10% WACC / 3%
terminal / 10-yr multi-stage DCF); the score is the gap between a grounded growth
estimate (**revenue 3-yr CAGR**) and that implied growth — a bigger positive gap
(grounded > implied) = cheaper-vs-expectations = higher score
(`reverse_dcf.reverse_dcf_score`). Folded into Value (no reweight), so it dodges
the P3 IC-gate.

**Data:** EV/FCF per name lives in `00-master/reverse-dcf.json`, refreshed by
`scripts/refresh_reverse_dcf.py` — currency-consistent per rule 19 (mapped ADRs
use the local listing, other foreign filers FX-convert; blank on
non-positive/unavailable FCF). `recalc` reads the json + the sheet's Rev-3y-CAGR;
a missing json makes the term drop out cleanly (Value = the five prior metrics).
**Refresh alongside objective refreshes (rule 9), then re-run `--sync`.**

**Effect:** 1 of 6 Value metrics ≈ 3.3% of TOTAL, so swings are small by design
(±3 pts). Rewards fast-growers whose multiple is justified by growth; penalizes
names whose multiple implies more growth than their recent revenue trend.
**Known limitation:** revenue-3yr-CAGR is a noisy grounded-growth proxy for
commodity/cyclical names (nat-gas E&P AR/RRC get dinged on a depressed revenue
trend) — a candidate refinement, documented not hidden.

**Amendment 2026-11-20 (Dom: "i don't want blanked metrics"): stand-ins, not
blanks.** A metric that is undefined because the business fails its test now
scores a band; only a true data gap stays blank (flagged). Same rule as the
rule-15 EPS and negative-EBITDA ND/EBITDA stand-ins. A blank drops out of its
category average, which flattered exactly the weak names (AMZN's TTM FCF went
negative and its Value rose 58 → 69).
- **P2 reverse-DCF:** FCF ≤ 0 (sheet FCF yield ≤ 0) → bottom band (15); EV ≤ 0
  on positive FCF → top (100); no 3-yr CAGR → current rev YoY is the grounded
  growth (`reverse_dcf.value_term`).
- **PEG:** EPS growth ≤ 0 or forward P/E < 0 → 99 (bottom band), in the
  Watchlist formula and `recalc` alike.
- **Revenue growth (CAGR and YoY):** from zero revenue → +100, to zero → −100,
  zero both → 0; a young company's whole history (≥ 1 yr) is annualized,
  flagged SHORT HISTORY; YoY is computed from the statement when Yahoo's is
  missing.
- **ND/EBITDA:** net cash with EBITDA missing → 0 (best band) whatever EBITDA is.
- **EV/EBITDA:** computed from EV and EBITDA when Yahoo omits the ratio.
- **ROIC:** foreign local listings are no longer skipped (`ROIC_SKIP_FOREIGN =
  False`; the metric is currency-neutral), and a name without four quarters
  uses its latest fiscal year, flagged ANNUAL.

### 22. Subjective floor removed: AI Thesis / Risk use (mean−1)×25 (added 2026-07-02, approved by Dom)

**P6 (finding F8).** AI Thesis and Risk map their 1–5 ratings to a subscore via
**(mean − 1) × 25** (1→0, 2→25, 3→50, 4→75, 5→100), NOT the old mean × 20 (which
floored at 20). A genuinely weak dimension can now drag the subscore to 0 rather
than banking 20/100 for free ("zero AI exposure still banked 20% credit on 20% of
the score"). Scoped to AI Thesis + Risk; **Momentum keeps rating × 20** (it blends
with the objective 50DMA band, so it isn't floored the same way). Lives in
`recalc_watchlist._assemble` and the Excel AI/Risk Score formulas
(`rebuild_watchlist_formulas.py`).

### 23. Collinear inputs (P4) + D5 dual-framework (P5): measured & disclosed (added 2026-07-02, approved by Dom)

**P4 — accepted double-counts (finding F4).** The flagged overlaps were measured
across the Watchlist (Pearson): **R3 Balance-Sheet-Risk ↔ Quality ND/EBITDA
+0.77**; **D2 Supply-Chain-Position ↔ D3 Moat +0.73**; **D5 Hyperscaler-Exposure
↔ D1 AI-Revenue-% +0.62** (vs ~+0.49 for a normal within-category pair).
Decision: **keep + disclose** (§5-5 option b) — each input adds a distinct angle
(R3 = holistic maturities/dilution vs the raw ratio; Position = pricing-power
bottleneck vs Moat = durability), so removing loses information; but the additive
sum DOES over-weight the shared signal, so treat a high-scoring "dominant crowded
AI winner" cluster with skepticism. **Future option if reducing the double-count
is wanted:** re-scope R3 to exclude leverage (already in ND/EBITDA), keeping only
maturities / dilution / going-concern — a rubric change + re-rate, not done here.

**P5 — D5 dual-framework (finding F9): RESOLVED as a reframe, normalization
rejected on evidence (2026-07-02).** D5 = supplier hyperscaler-revenue exposure
(Layers 1–8) OR buyer AI-capex commitment (Layer 9). F9 flagged two constructs in
one cross-layer-ranked column; and review #5 correctly killed an earlier false
claim that P1 cohorts "separate" them (they don't — D5 is subjective, not
peer-ranked, and enters the cross-layer TOTAL as an absolute value). **Examined:**
Layer-9 mean D5 = 3.7 vs supplier 3.3, half of L9 rates 5 — but those are the
mega-hyperscalers (META/MSFT/GOOGL/AMZN) genuinely at $30–80B/yr AI capex, so the
higher buyer mean is REAL, not a calibration error. **Tested the doc's proposed
fix** (percentile-within-framework normalization): it would dock those four ~1
TOTAL pt each for being correctly-common in their layer — under-crediting the real
AI leaders, the opposite of an improvement. **Decision: do NOT normalize.** Instead
D5 is reframed (rubric D5 section) as ONE dimension — *strength of AI-buildout tie*
— on a parallel 5-max-for-role scale, so a supplier's 5 and a hyperscaler's 5 are
deliberately-equivalent contributions (comparable by construction) even though the
raw evidence (">30% revenue" vs "$30B capex") must not be read literally against
each other. This closes the "two constructs, one column" concern at its root
without suppressing a real signal.

### 24. Cohort membership is governed (added 2026-07-02, review #3)

P1 percentile scores are ranks WITHIN a top-level-layer cohort, so cohort edits are
**score-determining** — adding a weak peer inflates the strong names' percentiles
with zero change to the companies. Governance:
- **Committed map:** `00-master/cohort-membership.md` (generated by
  `scripts/cohort_membership.py --update`) lists each cohort's members + per-metric
  eligibility (`pct` when the cohort has ≥8 non-null values, else `abs` fallback;
  Layer-09 col-F always `abs`). The Watchlist `Layer` column is the source of truth;
  this file is its **reviewable, diff-able projection**.
- **Drift gate:** `tests/test_cohort_membership.py` fails if the committed map ≠ the
  live Watchlist cohorts — you cannot change cohort membership/eligibility without
  the map (and its diff) moving with it.
- **On ANY cohort change** (add/remove a name, edit a Layer, or a metric crossing
  the n=8 line): run `python3 scripts/cohort_membership.py --impact <ticker>` to see
  how it shifts every incumbent's percentile scores (peer-inflation, quantified),
  then `--update`, and commit the new map in the SAME change — its git diff is the
  logged before/after.
- **Min-cohort-size guard** (rule 20): <8 non-null for a metric → that (cohort,
  metric) falls back to the absolute band (not merge-to-super-cohort). The map's
  `pct/abs` flags show this per cohort.

### 25. Portfolio weights must reflect scores — enforced + auto-applied (added 2026-07-02, Dom)

Position weights must never silently lag the scores (they did this session until a
manual `refresh_targets` run). Two mechanisms now guarantee it, no manual step:
- **Auto-apply:** `recalc_watchlist.py --sync` — the finalize step run after ANY
  score change (objective refresh, re-rating, methodology, cohort edit) — chains
  `refresh_targets.refresh()`. **Freeze-safe:** refresh_targets rewrites the Targets
  only when a HELD name's tier or the roster membership changed since the last
  logged model event; within-tier drift freezes (no churn). So the normal workflow
  re-weights itself. `--no-reweight` opts out.
- **Gate:** `python3 scripts/refresh_targets.py --check` and
  `tests/test_targets_reweight_gate.py` fail when `pending_rebalance()` is True —
  the committed Targets don't reflect the live scores. **Stale weights are a build
  failure**; you can't commit a score change without the portfolio reflecting it.
  Offline (no yfinance — the whole portfolio path now imports yfinance lazily).

`pending_rebalance()` = the `fire` signal: membership or a held tier changed since
the last model event (measured against the event's stored tiers, NOT the Targets
sheet, so an out-of-band score edit can't hide staleness). Rule 18 (refresh_targets
is the single Targets writer) still holds — this just makes running it non-optional.

**Amendment 2026-11-01 (Dom-approved): the gate guards commits, not publishing.**
`tests/test_targets_reweight_gate.py` is deselected in `daily-refresh.yml`,
`deploy-site.yml`, and the `ci.yml` run for the automated
`automation/performance-series-v2` PR. Every other PR keeps it. Why: the gate
goes red by design when an exit clock comes due, and it was also stopping the
site's performance update, which never touches Targets (all four refreshes on
2026-10-31 failed this way).

### 26. Exit-pending clock lives in performance-config.json (added 2026-08-02, approved by Dom)

**Context:** The 2-run exit confirm clock was persisted only in the Targets sheet's
Status column, but freeze-snapshot gating (rule 18 spec) rewrites that sheet only
when a rebalance fires. A holding drifting below the exit score **without** a tier
crossing keeps membership unchanged (hysteresis holds it while pending), so the
freshly computed EXIT PENDING was printed to stdout and discarded — the clock
restarted every run and the exit could never confirm. Observed 2026-08-02:
GOOGL/META/AMZN flagged EXIT PENDING while the sheet showed HOLD from 2026-07-16.
Same failure family as the MU tier/weight inversion (rule 18): cross-run state
stored in a display artifact instead of the model of record.

**Rule:** The clock is a top-level `exit_pending: {ticker: since-date}` map in
`tracking/performance-config.json`, maintained by `refresh_targets.py` on every
real run — below-exit names start/keep a clock; recovery above exit clears it; a
prior-date clock still below exit confirms the EXIT (fires a rebalance). Frozen
runs save only the config; the workbook stays byte-untouched and the sheet's
Status column is display-only, written at rebalances. Dry runs (`--dry-run`,
`pending_rebalance()`, the rule-25 gate) never mutate the map. **Enforcement:**
once a clock is a day old and the name is still below exit, `pending_rebalance()`
turns True — the rule-25 gate fails until the confirming run executes the exit
(the suite going red the day after a clock starts is the design working, not a
bug). The Sizing Rules sheet is authoritative for entry/exit params; the
`NEW_PARAMS` code defaults only seed missing rows — keep them in sync. Spec:
`docs/superpowers/specs/2026-08-02-exit-pending-clock-persistence-design.md`.

### 27. Layer 11 — Robotics & Physical AI (added 2026-08-02, approved by Dom; renumbered from 26 in the 2026-08-04 merge — the exit-clock rule above landed on main first)

**Context:** Dom flagged robotics underexposure; a six-pass research sweep added 41 names
(38 in new Layer 11, ALGM/MELE.BR in Layer 6 for cohort coherence). Decision record +
exclusions + watch-items: `11-robotics/robotics-universe-2026-08-02.md`.

**Conventions (all approved 2026-08-02):**
- **D1 for L11** = robotics/physical-AI revenue *as the demand driver* (not strictly
  AI-driven revenue); humanoid-ramp specificity lives in D5, not double-counted. AI-DC
  revenue counts toward D1 under the standard definition.
- **D5 for L11** = third lens on the rule-23 parallel scale: contracted/quantified tie to
  the robotics ramp for the company's role (bands in the rubric; deck-only BOM claims cap at 2).
- **R1 government-customer convention:** USG is a monopsony — grade program/branch
  diversification within the government book, don't mechanically floor defense names at 1.
- **M3 edge-case precedents** (premium placement buys = 4; de-minimis buys keep the
  mechanical rating, flagged; foreign default-3 yields to adverse public data) — rubric M3 section.
- **Tickers:** foreign L11 names use local lines (6954.T, KGX.DE, DRO.AX, AUTO.OL, HK lines)
  per the 5347.TWO/0981.HK precedent; mixed-currency rows ride the rule-19 general FX branch.
  Col F stays standard EV/EBITDA bands (not EV/FCF or EV/MW). R5 defaults to 5 (rule 16 scope
  unchanged). Denylist: LAZR (recycled to an ETF), ASTVF (≠ AutoStore).
- **Market-cap corruption check:** after any split/ADS-ratio change/dual-class event, verify
  yfinance caps against an independent source before trusting cap-derived ratios (HSAI 1:8-split
  and MBLY Class-A-only artifacts, both corrected + audit-logged 2026-08-02).

### 28. Portfolio construction v2: rank selection, inverse-vol sizing, shadow instrumentation (added 2026-08-07; BUILT, migration pending Dom)

Spec: `docs/superpowers/specs/2026-08-07-portfolio-construction-v2-spec.md`. One
sentence: the score chooses the names by rank, trailing volatility chooses the
sizes, equal-weight rides shotgun as the permanent null, and three score-bands
run ahead as scouts.

- **Mode switches** live in `tracking/portfolio-config.json` (defaults
  `sizing.mode=tier` / `selection.mode=score` reproduce pre-v2 behavior
  exactly). **The live portfolio does NOT change until Dom approves the
  migration table** — `python3 scripts/migrate_portfolio_v2.py` prints it;
  `--apply` (Dom-gated) flips the modes, sets sheet Entry/Exit rank to 15/18,
  and logs ONE `sizing_migration_invvol` event (the history seam; nothing
  restated).
- **Selection (rank mode):** enter at rank ≤ N=15, exit below rank M=18;
  16–18 is the hysteresis dead-band (N/M raised to 25/28 on 2026-12-15 — see
  the amendment below); ties break score→incumbency. N/M live on
  the Sizing Rules sheet (rule 26); the rule-26 2-run exit-confirm clock still
  wraps every rank exit. Do NOT tune N/M against the 10-week history.
- **Sizing (inverse_vol mode):** 1/max(σ₆₀d, 0.005) normalized, 12% cap / 3%
  floor (`position_sizing.py`, pure). Re-size trades only on membership events
  and a monthly drift-band pass (±25% relative; stamp in config
  `sizing_state.last_resize_check`); never intra-month on vol alone. Tier
  crossings no longer fire events in this mode, and the rule-18 monotonicity
  gate self-scopes to tier mode (inverse-vol weights are deliberately not
  score-ordered).
- **Event `kind`:** every rebalance event now carries
  `membership | tier | resize_monthly | manual_resize | sizing_migration_invvol`
  alongside the human-readable reason.
- **Shadows (live now, forward-only, no backfill):** `EW_ROSTER` (equal-weight
  twin of the model's own events — MODEL − EW_ROSTER is the standing sizing
  audit; tripwire: two consecutive quarters behind → revert to equal-weight,
  pending Dom's confirm) and `BAND_TOP/NEXT/TAIL` (EW of ranks 1–15/16–25/26–40,
  rosters kept in config `shadow_events` by refresh_targets). All on the site's
  Performance tab, hidden by default. Pre-registered decision rule: after two
  full quarters, BAND_NEXT keeping pace with BAND_TOP justifies raising N;
  lagging materially holds N.
- **Score panel:** every scoring pass appends `date,ticker,total_score,rank,tier`
  per name to `tracking/score-history.csv` (hooked in `sync_scores` and real
  `refresh_targets` runs; date-deduped, append-only, NEVER rewritten or
  backfilled — treat like the site privacy gate). This is the panel all future
  IC/cutoff work requires.

**Amendment 2026-11-21 (Dom): the Performance tab tracks the alternative
builds under consideration instead of the shadows.** Three forward-only
trackers, equal weight, re-picked from the tradable universe on every real
`refresh_targets` run with no hold band or exit clock: `MODEL_TOP25` (live
score, top 25), `VQR70_TOP15` and `VQR70_TOP25` (only names with AI Thesis
score >= 70, ranked on Value/Quality/Risk at 20/20/15 rescaled to 100%,
frozen in `refresh_targets.VQR_WEIGHTS`). On the chart each starts at the
Model's value on its first day. Live from 2026-11-21. **Backfilled from
2026-08-12 (Dom, same day; overrides this rule's forward-only clause for these
three only):** `scripts/backfill_alt_builds.py` writes events marked
`rebuilt: true`, drawn dashed on the site. MODEL_TOP25's backfill is
point-in-time (score-history.csv); the V/Q/R backfill re-runs today's recalc
on each date's committed workbook, so it carries hindsight from later
methodology fixes, and V/Q/R was chosen on this window. Read the dashed part
as context, never as evidence for adopting a build.
EW_ROSTER, INVVOL_ROSTER and BAND_* are no longer shown but are still
recorded, so the rule-28 and rule-33 comparisons keep their history.

**Amendment 2026-12-15 (Dom): the portfolio holds the top 25, not the top
15.** Sizing Rules: Entry rank 25, Exit rank 28 (the same 3-rank hold band),
Max positions 20 → 30 so the ceiling never binds inside the band; the
`NEW_PARAMS` seeds match. Evidence: the live (never backfilled) band scouts
from 2026-08-11 to 2026-12-15 — ranks 16–25 (BAND_NEXT) −9.5% against ranks
1–15 (BAND_TOP) −26.1% — which is the pre-registered "BAND_NEXT keeps pace"
outcome, taken about two months before the two-quarter mark by Dom's call.
MODEL_TOP25's live stretch (from 2026-11-21) is too short to add anything.
Everything else is unchanged: equal weight (now 1/n of ~25), the rule-26 exit
clock, the rule-35 entry gate, the rule-30 tradability filter. Seam stamped
(rule 32-C). The BAND_* boundaries stay at 15/25/40 so their history stays
comparable; MODEL_TOP25 now nearly coincides with the Model (as EW_ROSTER did
after rule 33). The V/Q/R trackers keep running for the weights question.

**Amendment 2026-12-24 (Dom): Frontier Lab Sleeve sits beside the Top 25.**
See rule 41. The Top-25 rank rules, hysteresis, and exit clocks are unchanged
for every name that is not a sleeve hold. Equal weight is 1/N across the
combined roster (Top 25 + sleeve).

### 29. Live execution boundary — read-only Claude, one order writer, tracking/live/ privacy (added 2026-08-09, approved by Dom)

Spec: `docs/superpowers/specs/2026-08-09-agentic-execution-pipeline-spec.md`.
Three invariants, each with rule-18/site-gate standing (never weaken):

- **Execution boundary:** Claude — any session: local, cloud, or scheduled —
  uses Robinhood MCP **read tools only** (accounts, positions, balances,
  orders, quotes, history). No session may call an MCP order/write tool, and
  no LLM may be inserted between a ticket and an order. This is an Anthropic
  platform rule, not a preference; designing around it is out of scope.
- **One order writer:** `scripts/execute_ticket.py`, run by Dom, is the ONLY
  code path that transmits orders (the order-tool name appears nowhere else in
  the repo). It validates the full C2 gate set (checksum, expiry,
  executed-once receipt, roster allowlist, notional/cash/turnover/ACCOUNT_CAP
  caps, kill switch `tracking/live/trading-halt.flag`, live-quote sanity) and
  refuses the whole ticket on any failure. Default is dry-run; `--confirm`
  sends. Caps live in `tracking/live/executor-config.json` (deliberate edit,
  never a CLI flag). Cap values live ONLY in that gitignored config — never in
  committed text (the repo is public; even the account's size is §E-scoped).
- **Privacy boundary:** everything with real dollars, share counts, account
  numbers, or order IDs lives under `tracking/live/` (gitignored — tickets,
  receipts, recon snapshots, executor config). Committed artifacts
  (`tracking/live-status.json`, `tracking/live-vs-model.json`) carry only
  booleans, dates, counts, tickers, and relative percentages, enforced by
  fail-closed sanitizers in `reconcile_account.py` +
  `tests/test_privacy_live_trading.py`. The friend-facing site shows nothing
  from the live pipeline.

Operational notes: reconciliation (`scripts/reconcile_account.py`) runs in
attended sessions + weekly-scan — NOT a headless cron, because MCP OAuth does
not survive headless runs (O1, answered 2026-08-09; re-test after token-handling
updates). Ticket generation hooks every real `refresh_targets` model event and
computes share deltas from the latest recon snapshot (actuals, never assumed
holdings); no snapshot → loud refusal, no ticket. Anomaly recon auto-raises the
halt flag (unknown-provenance position, negative cash, unexplained equity move)
— the halt stops future executions, it never sells. **Ticket TTL is counted in
US trading days, not wall-clock hours (2026-09-08):** `expires_at` = the 16:00 ET
close of the `TICKET_TTL_TRADING_DAYS`-th (default 2) trading day after the ET
creation date, via `scripts/trading_calendar.py` (rule-computed NYSE holidays;
ad-hoc closures go in `AD_HOC_CLOSURES`). The launchd executor only fires at
06:35 PT on trading days, so the old 48h window could hold zero attempts — the
2026-09-04 ticket expired Sunday, before the first post-Labor-Day slot. A stale
`TICKET_TTL_HOURS` in `executor-config.json` is ignored and flagged. The C2.1
expiry gate is unchanged: the fix moves the stamp, never the enforcement.

**Amendment 2026-09-08 (Dom-approved, surfaced by the rule-33 flip):** two
C2 gate-set changes in `execute_ticket.py` / `executor_cron.py`. (1) **Sell
proceeds fund buys:** C2.3 now checks `buys ≤ cash + sells × (1 −
SELL_PROCEEDS_HAIRCUT 2%)` instead of idle cash alone — a resize or
membership swap in a fully invested account has ~no idle cash, and every
ticket that had ever filled was buys-from-cash. The run loop places sells
first and **waits for the proceeds to appear as cash** (poll ≤90s) before
sending buys; if funding never lands the buys are receipted `not_sent` and
reported as failures (remediation = a new ticket, never a re-run). (2)
**Regenerate on quote drift:** a scheduled refusal whose failures are ALL
C2.5 stale-quote failures regenerates the ticket once with live quotes and
the same actual holdings, then executes that; any other failure, or a
still-stale regeneration, halts as before. Evening-generated tickets
tripped the 3% drift gate at the open on 2026-09-08 (TSM/ALAB/VRT) and the
covering-ticket check blocked the refresh. Both changes are gate changes,
hence logged here; the halt flag remains Dom's alone to clear.

**Amendment 2026-09-09 (Dom-approved): tickets are self-funding, and
exit-clock names are never bought.** (1) `trade_ticket.compute_orders`
scales buys pro-rata so their total never exceeds idle cash + same-ticket
sell proceeds at the haircut (`DEFAULTS['SELL_PROCEEDS_HAIRCUT']`, the ONE
constant the executor's C2.3 gate also reads — a scaled ticket passes that
gate by construction); buy shares round DOWN at 4dp; dust is re-applied after
scaling; the `funding` block on the ticket records cash / proceeds / scale;
the residual underweight is picked up by the next drift pass. Why: dust
suppression is asymmetric — five suppressed sell-side overweights starved the
buy side and the 2026-09-08 ticket failed the cash gate by 8% even with
proceeds credited. (2) Names in `exit_pending` (a running rule-26 clock) are
excluded from the buy side (`generate_trade_ticket._exit_pending` →
`no_buy`); their sell legs are unaffected. Why: NTAP was to be bought at full
weight on 2026-09-09 with its exit clock already running — buy-then-sell
within a week is churn, not a signal (Dom).

**Amendment 2026-10-04 (Dom-approved): dust guard lowered from $25 to $5.**
`MIN_ORDER_NOTIONAL` (`trade_ticket.DEFAULTS`, mirrored in the gitignored
executor config) suppresses orders below it. The original $25 was an
unreasoned first-build default; at the live account's size it hid nearly every
drift correction — on 2026-10-02 twelve of sixteen names were more than 5% off
target and only one gap cleared the guard. A floor stays because the broker
rejects fractional orders under $1.

**Amendment 2026-10-05 (Dom-approved): scheduled monthly rebalance + login
preflight.** The launchd executor (`executor_cron.py`, open mode) now (1)
proves the Robinhood login with one READ call before any step and, on a 401
or missing token, notifies "re-authenticate via /mcp" and runs nothing — the
2026-09-15..22 runs all died on a 401 buried in the log; and (2) on the first
trading-day run of each calendar month reconciles from live reads and
generates one full two-way ticket to the Targets weights (`kind:
rebalance_monthly`), which then passes through the ordinary execute step and
every C2 gate. Memory is `heartbeat.json` `rebalance_monthly`; no fresh
snapshot → no ticket, no stamp, retry next trading day. Why: nothing
scheduled ever generated a ticket for drift alone (tickets followed model
events only), so under-filled positions sat for a month — RDDT was 35% under
target on 2026-10-02. Dom chose full rebalancing over a buys-first design
(tax deferral was not worth a drifted book). This is the LIVE-account
rebalance; the model's own monthly drift-band pass (rule 28 A2) is separate
and unchanged. Still Dom's alone: loading the launchd job, `--confirm` runs,
and clearing the halt flag.

**Amendment 2026-10-05 (Dom-approved): the executor has its own
self-renewing login.** `scripts/robinhood_auth.py` holds a separate OAuth
login for the executor in its own Keychain item and renews it before expiry;
`execute_ticket.py` tries it first and falls back to the Claude Code session
if it is unavailable. Why: the borrowed Claude Code token is renewed only
when a Claude session touches the connector, which is what expired under the
2026-09-15..22 runs. `robinhood_auth.py login` is Dom's action (browser
approval), never a Claude session's; the module names no order tool and the
one-order-writer invariant is unchanged. The preflight's fix-it message now
points at that command instead of /mcp. First renewal was still unproven on
the day of the change (token issued 2026-10-05, ~10-day life).

**Amendment 2026-10-12: a rejected login triggers one renew-and-retry.** The
2026-10-12 scheduled run got a 401 with two days left on the token's local
expiry, reported "login expired", and ran nothing; a forced renewal
(`robinhood_auth.py renew`) then worked first time with no browser. The server
decides when a token is dead, so `RobinhoodTransport._post` now treats a 401
as the trigger: renew once, retry once, never loop. Why the token died early
is unconfirmed (a newer login for the same account is the likely cause). If
renewal is refused the 401 surfaces as before and Dom runs `login`.

**Amendment 2026-10-11 (Dom-approved: "i want all the cash invested …
please fix"): buys are dollar orders sized to live cash; the 2% sizing
buffer is gone.** Idle cash sat at 2–4% of the account after every ticket,
by design: `CASH_BUFFER_PCT` held 2% back (added 2026-08-17 after share-count
market buys overspent and the last order of a ~100% ticket bounced), and the
unspent slice of the sell-proceeds haircut plus dust added to it. Two
changes: (1) `trade_ticket.DEFAULTS['CASH_BUFFER_PCT']` is **0** — targets
are sized against all of equity; (2) `execute_ticket.allocate_buys` — once
sells have landed, the executor reads live cash and sends each buy as a
**dollar-amount** market order (`dollar_amount`, never `quantity`), pro-rata
to the ticket's buys, summing to live cash less a small reserve
(`CASH_RESERVE_PCT` 0.25%, min $0.25). The broker spends exactly the dollars
named, so a buy cannot fail for lack of funds — the thing the buffer
existed to prevent. Bounds, so a ticket never deploys cash it did not plan
for: buys grow at most `SWEEP_MAX_SCALE` (10%) over the ticket, no order
exceeds `MAX_ORDER_NOTIONAL`, slices under $1 are receipted `not_sent`.
Sells are unchanged (share counts). The receipt gains a `sweep` block
(live cash, scale, sent, left idle). Simulated on the 2026-10-05 snapshot:
idle after a full ticket falls from ~1.9% of equity to ~0.03%. **Unproven
live on the day of the change** — dollar orders have never been sent by this
pipeline; the first receipt is the test. The C2 gate set is otherwise
unchanged, and the one-order-writer invariant stands.

**Amendment 2026-10-30 (Dom-approved): exit sells pass the roster gate.** C2.2
refused every order for a name outside Targets `Include?=Y`, sells included, so
a name the model exited could never be sold: the AMZN exit was refused every
morning from 2026-10-19 and raised the halt on 2026-10-28. A sell of an
off-roster name now passes when a live positions read shows the account holds
it and the order does not exceed the shares held. Buys stay roster-only, and a
sell of a name the account does not hold is still refused. The rest of the C2
gate set is unchanged, and the halt flag remains Dom's alone to clear.

### 30. Tradability filter: foreign listings can't enter the portfolio (added 2026-08-11, approved by Dom)

**Context:** 6861.T (Keyence) entered the model at rank 12 / 8.61% — a weight the
execution pipeline can never fill (Robinhood/Fidelity trade US listings only).
19 foreign local lines (rule 27 tickers) shared the selection universe.

**Rule:** `selection.tradable_only: true` in `tracking/portfolio-config.json`.
A ticker is untradable iff it contains an exchange-suffix dot
(`portfolio_sizing.is_tradable`). When on: selection entry/exit ranks are
computed over the tradable universe only; a held untradable name exits
**immediately** via the dead/delisted branch (a constraint is not a signal — no
2-run clock); BAND_TOP/NEXT/TAIL rosters rank the same filtered universe
(forward-only seam, 2026-08-11). **Unchanged by design:** Watchlist membership
and all scoring (rule-24 cohorts intact — do NOT remove foreign names from the
Watchlist; that would shift the survivors' percentile scores), the full-universe
`score-history.csv` panel, and the site. Flag off (or absent) reproduces
pre-2026-08-11 behavior exactly. Spec:
`docs/superpowers/specs/2026-08-11-tradability-filter-design.md`.

**Amendment 2026-10-05 (Dom-approved): explicit broker list for OTC ADRs.**
The suffix-dot test cannot see over-the-counter ADRs, which carry plain
US-style tickers. SBGSY entered the model at rank 15 on 2026-10-05 and the
broker's tradability lookup returned "not found". `is_tradable` now also
rejects any ticker in `portfolio_sizing.BROKER_UNTRADABLE` — names the broker
does not list (SBGSY, ABBNY, TOELY, HHUSF) and names it takes whole-share
orders only for (HTHIY, BESIY; the pipeline sizes in fractional shares). This
replaces the original "no per-name list" design choice for this one case.
**When adding any OTC or five-letter foreign ticker to the Watchlist, check it
against the broker's tradability lookup (a READ tool, rule 29) and add it to
the list in the same change.** Everything else in rule 30 is unchanged:
Watchlist membership, scoring, cohorts and the score panel still include
these names. No seam was stamped: a tradability constraint cannot start an
exit clock, and a seam would have damped unrelated data-driven clocks.

**Amendment 2026-11-20 (Dom): untradeable names are benchmarks only.** They
stay on the Watchlist because the percentile cohorts need them: deleting the
25 would drop Layer 2 to 7 names and Layer 5 to 5, under the 8-name minimum,
so those layers would fall back to absolute bands (simulated: ETN +5.4, PWR
and MTZ +4.1, POWL into the top 15) with no change in the companies. Their
objective data refreshes with everyone else's. They get no research: the
rating-integrity audit (and so the research rotation and its gate) skips
them, because their ratings move only their own score, which never trades.
Reports list their data gaps on one separate line.

### 31. Earnings sentinel: event-driven refresh for portfolio-relevant names (added 2026-08-13, approved by Dom)

Spec: `docs/superpowers/specs/2026-08-13-earnings-sentinel-design.md`. A
weekday 18:30 ET scheduled task (`earnings-sentinel`, prompt versioned at
`docs/ops/earnings-sentinel-task.md`) watches **current holdings ∪ top 25
tradable ranks** and, per `scripts/earnings_sentinel.py` (state:
`tracking/earnings-sentinel-state.json`, machine-local/gitignored — process
state, not project state), fires two phases per report:
**briefing** the evening of the print (context briefing + news-log + rule-9
>15%-surprise flag; ratings untouched per rule 12) and **mechanical re-score**
on the first post-reaction close (objective chain → `recalc --sync` →
rule-25/29 ticket on a real model event; trades execute via Dom's launchd
executor next morning, ~26h/~41h print-to-trade for BMO/AMC reporters).
Reports with no yfinance date, or older than 5 days when first seen, fall to
the weekly scan — which remains the rule-9 catch-all (Yahoo statement lag).
The sentinel session is read-only toward Robinhood (rule 29 unchanged); a
ticket refusal on a stale recon snapshot is notified, never worked around.

### 32. Unseen-value fixes: capitulation flag, acceleration-aware P2, methodology-seam damping (added 2026-08-31, approved by Dom)

**Context:** Post-mortem on the CRM (exited 2026-06-10, +53% after), ZS
(2026-06-18, +50%) and PLTR (2026-07-02, +44%) exit misses — vs QQQ ~flat and
SMH −6 to −16% over the same windows. The exit engine was NET GOOD (the same
period's exits dodged APP −41%, WDC −31%, ALAB −28%, VRT −23%, ARM −22%), so
these are targeted mechanism fixes, not a re-tuning; rule 28's
don't-fit-the-short-window discipline applies. Spec:
`docs/superpowers/specs/2026-08-31-unseen-value-abc-design.md`. Three parts:

- **A — Capitulation flag** (`scripts/capitulation_flag.py`): mirror of rule
  14. Fires when P/S ≤ 10th percentile of the name's own 3-year range AND
  rev YoY ≥ its 3-year median (trough multiple, fundamentals intact — the
  CRM-2026-06 setup; verified it fires on CRM's exit date and correctly does
  NOT on ZS, whose growth was genuinely decelerating). **Qualitative red flag,
  NOT a scored metric.** Runs in `/refresh-context` and weekly-scan Step 7d
  (on every exit-side name). Each firing logs a rule-17 forecast
  (`--log-forecast`, dimension `signal.capitulation`, template
  REL_STRENGTH_1Q, base-rate 0.55, one open forecast per name) — the signal
  must earn ~30 resolved forecasts of calibration evidence before any scored
  version is even proposed.
- **B — Acceleration-aware P2 grounded growth** (`reverse_dcf.py`): the
  rule-21 grounded-growth clamp stays 25% by default, but when BOTH trailing
  3-yr CAGR AND current rev YoY ≥ 30% (sustained + current hypergrowth), the
  cap extends to 40% with grounded = min(max(CAGR, YoY), 40). Fixes the
  PLTR-shaped blindness (implied growth 30% vs actual 85% read as
  "overpriced") without turning P2 back into a growth factor; decelerators
  and one-quarter spikes keep the conservative clamp. Deploy impact
  (2026-08-31): 6 names up ≤1.5 pts (NVDA/CRDO/ALAB/PLTR/FIX/SNOW), zero
  rank-15/18 crossings.
- **C — Methodology-seam damping** (`refresh_targets.py --seam "reason"`):
  all three misses were exited on methodology-DEPLOY days (50DMA launch,
  threshold experiment, P1 go-live), not company news. A deploying session
  stamps a seam (`methodology_seam` in performance-config.json); exit clocks
  STARTED inside the 7-day window cannot confirm until it closes, so the
  market gets a week to disagree with new methodology before the model trades
  on it. Clocks predating the seam (data-driven) confirm on schedule;
  `--resize` and dead/untradable exits bypass as before; the rule-25 gate
  stays green while a confirm is seam-damped. **Stamping the seam before
  `recalc --sync` is part of every methodology deploy** — same standing as
  the rule-10 rebuild-formulas note.

**Boundary (do not weaken):** A stays qualitative until calibration proves it;
B's gate/cap constants are principled priors, not fit parameters — do not tune
them against realized returns (rule 28); C damps only methodology-triggered
exits — it must never be widened into a general reluctance to exit.

### 33. Sizing flipped to equal weight; inverse-vol retired to a shadow (added 2026-09-08, approved by Dom)

**Decision, and what it is NOT.** `sizing.mode = "equal"` in
`tracking/portfolio-config.json` (1/n of the invested budget,
`position_sizing.equal_weights`). This was a **prior-driven** call, not a data
verdict: after the 2026-08-07 inverse-vol migration the model trailed its
equal-weight twin by 0.4 pts over 20 bars (t ≈ −0.25 — noise; the visible
pull-away on the site chart came in the Aug 1–7 week under the OLD tier
sizing). The reasons were structural: inverse-vol underweights whatever moved
most in the last 60 days, which in this universe is the high-beta names the
thesis is selected for (SNDK/CRDO/ALAB/MU sat at the 3% floor while
GMED/NTAP/MSFT/META sat near 9%), and the v2 spec's own confidence framing
only ever rated "inverse-vol beats equal-weight" a lean (+1.6 pts inside
noise). Neither one nor two quarters of the A4 tripwire could have resolved it
(tracking error ~8%/yr → ±4 pts per quarter), so shortening the tripwire was
rejected as changing a stopping rule after peeking. Event:
`sizing_migration_equal` on 2026-09-07 (same-day-merged with the NTAP entry;
the reason string records the absorbed event). Seam stamped (rule 32-C).

**Mechanics.** Equal mode behaves like inverse-vol everywhere the score is
not the sizer: tier crossings don't fire, the rule-18 monotonicity gate is
scoped to tier mode, and the monthly ±25% drift-band re-size (spec A2) keeps
running so the live book is not buy-and-hold. Selection (rank N=15/M=18),
the sizing params (they still feed the shadow), and BAND_* are untouched.

**Shadow swap (spec A4 roles reversed).** `INVVOL_ROSTER` in
`shadow_events` — `{date, roster, weights}`; `chain_linked_growth` now honors
per-event weights — records what inverse-vol WOULD size, re-targeted at every
fired model event and every monthly pass (full re-target; the live drift-band
filter is not replayed — a documented simplification). Seeded with the book's
final inverse-vol allocations so it starts where the model left off.
`EW_ROSTER` stays as the historic record and coincides with MODEL from the
flip on. Site: "Same picks, volatility-sized", hidden by default.

**Pre-registered mirror tripwire (do not shorten after peeking):** if
INVVOL_ROSTER beats MODEL over two consecutive quarters from 2026-09-08,
bring it to Dom with the data — revisit, never auto-revert. Do NOT tune caps,
floor, drift band, or N/M against this window (rule 28).

**Ticket supersession (latent bug fixed in the same change).** A new ticket
now renames every older still-actionable ticket (un-receipted, unexpired) to
`superseded-<name>` so it leaves the executor's `ticket-*.json` glob
(`generate_trade_ticket.retire_superseded`). Before this, the scheduled
executor ran the newest ticket one morning and fell back to the stale one the
next — the unexecuted 2026-09-07 NTAP entry ticket would have re-executed the
day after the equal-weight resize filled. Receipted and expired tickets are
untouched; nothing is deleted (B3 append-only preserved).

### 34. ROIC is computed, not curated: TTM NOPAT / capital employed (added 2026-09-08, approved by Dom)

**Context:** ROIC (Watchlist col 11) was the last hand-curated objective input.
`refresh_objective_inputs.py` printed "curated input, not fetched" on EVERY
refresh and kept whatever was last typed, so the column rotted: **84 of 214
blank** (including all 39 Layer-11 robotics names, and 19 foreign lines blanked
for an FX reason that does not apply), hand-rounded values sitting beside
computed ones, and outright garbage (CRWD **−1263%** from a near-zero
denominator; PLUG **+28%** for a deeply loss-making company). Under rule 20 ROIC
is percentile-ranked *within* its layer cohort, so a rotten column mis-ranks the
whole cohort, and 84 blanks kept two cohorts below the n=8 line entirely.

**Definition:**

    ROIC = TTM operating income x (1 - effective tax rate) / (total assets - current liabilities)

- **TTM, not last fiscal year.** Annual statements describe a different company
  for fast-growing names. Matches the rule-9 TTM convention.
- **Denominator is capital employed (TA − CL).** The financing form
  (debt + equity − cash) was tried FIRST and **rejected on the data**:
  subtracting all cash collapses the denominator for cash-rich names and
  manufactures returns — NTAP 0.5B of "invested capital" on 6.9B revenue →
  **262%**; PLTR **451%**; GEV 1.63B on 41B revenue → **110%**. Those rank a
  storage vendor above NVDA on capital efficiency: an artifact, not a finding.
  TA − CL is the classic ROCE denominator — bounded, never near-zero for a going
  concern. Cost: idle cash sits in the base, so cash hoarders score lower
  (defensible — uninvested cash isn't earning an operating return).
- **Goodwill INCLUDED** (it is inside total assets). Deliberate: it marks down
  serial acquirers (AVGO 28.7 → 20.0) rather than letting them look efficient
  for capital they really did spend. This is a capital-allocation framework, so
  the denominator is all the capital.
- **Tax rate** = TTM tax / TTM pretax, clamped to **[0, 0.35]**, 21% fallback
  when pretax ≤ 0. The floor is 0, NOT 10%: genuinely low effective rates are
  real (AVGO ~3.8%, CIEN ~8.8%) and a 10% floor understated exactly those names.
  The floor only stops a net tax *benefit* lifting NOPAT above operating income.
- **Blank only when capital employed ≤ 0** or <4 quarters exist. Negative ROIC
  is KEPT — percentile ranking puts a loss-maker last harmlessly, and the value
  is real information.

**Statement lag (do not assume current):** yfinance quarterly statements can
trail a company's own reporting by a full quarter, per-name and silently. On
2026-09-08 CIEN's latest quarterly column was 2026-04-30 though it had reported
2026-08-01 five days earlier — a naive 4-quarter sum returned the year ending in
APRIL and looked normal. `roic.statement_roic` compares against
`info['mostRecentQuarter']` and flags **STALE** (9 names did on deploy day). A
stale ROIC still beats a frozen one, but it must be visible (rule 3). Upgrade
path if it bites: SEC XBRL companyfacts, deriving Q4 = FY − 9M (Q4 is never
tagged standalone). *Built 2026-11-20: `sec_statements.py`, see Data sources §2.*

**Scope:** foreign LOCAL listings are excluded (`batch_score.ROIC_SKIP_FOREIGN`)
by Dom's choice 2026-09-08 — **not** an FX limitation. ROIC is currency-neutral
(numerator and denominator share the reporting currency), unlike the rule-19
price-based ratios. Flip the constant to cover them. *Flipped 2026-11-20 (no blanked metrics, see rule 21 amendment).*

**Deploy impact (2026-09-08):** 191 of 195 non-foreign names computed (63 blanks
filled, 126 values corrected; the 4 gaps are ADRs without quarterly statements).
Layer 11 (0 → 23) and Layer 08 (6 → 8) crossed the n=8 line into peer ranking.
Mean |score move| 0.68 pts, 5 tier changes, top-8 essentially unchanged. New
values run systematically lower than the old column (NVDA 103 → 60, MSFT 29 →
21) — irrelevant under percentile scoring, only relative order matters. Seam
stamped (rule 32-C); NTAP fell to rank 20 and its exit clock is seam-damped to
2026-09-15. Impact method: rule-24 style before/after against a temp workbook.

**Amendment 2026-10-16 (approved by Dom; seam stamped): Yahoo's "special charge"
add-back.** Yahoo's "Operating Income" adds back whatever it files as a special
charge. Right for one-offs, wrong for SHOP: it files Shopify's "transaction and
loan losses" (an operating line on the 10-Q) as restructuring, printing Q2 2026
operating income of $629M against the 10-Q's $488M (ROIC 14.96 → 11.67). Names
on `roic.GAAP_OPERATING_INCOME` use the GAAP line ("Total Operating Income As
Reported"); a name joins only on cited income-statement evidence (the rule-15
standard). Every other name keeps Yahoo's line, so one-off impairments stay out.
A `REVIEW` flag fires when Yahoo strips charges in all four quarters worth >10%
of operating income — a prompt to read the 10-Q, never a value change. Rejected:
GAAP for every name (puts one-off impairments into 40+ names, e.g. MBLY's −$3.8B
goodwill) and a recurrence-steadiness cutoff (the cutoff itself would pick names).
Note "Revenue − Total Expenses" and "EBIT" both equal Yahoo's adjusted figure, so
neither detects the gap. LMND/UPST stay blank: no operating-income line and an
unclassified balance sheet (no current liabilities) — a separate question
(see the next amendment).

**Amendment 2026-10-16 (approved by Dom 2026-10-17; seam stamped): financial-company templates.**
Yahoo files insurers and lenders (LMND, UPST — the only two on the Watchlist)
with no operating-income line and no Current Liabilities, so both were blank.
When the operating line is absent altogether, ROIC = (Total Revenue − Total
Expenses, else Pretax Income) × (1 − tax) / stockholders' equity, flagged
`FINANCIAL TEMPLATE`. Their income is already after interest (UPST books its
funding interest as an operating expense), so equity is the matching base;
equity + debt would charge the debt twice. Known cost: a return on equity is
amplified by leverage relative to the TA − CL names it ranks against.
Non-positive equity blanks. A name with an operating line but no Current
Liabilities stays blank (before-interest income over equity would flatter it).

### 35. Entry gate: research before entry (added 2026-10-06, approved by Dom)

**Context:** A score built from quarterly filings and 1–5 ratings cannot react
to an event that landed yesterday. Twice in two days the model would have
bought a name the day after one: SBGSY (a $22.6B acquisition announced the day
it entered) and APP (a county enforcement action filed the day before, with
its regulatory rating already at the floor of 1, so there was nowhere lower for
the score to go). Options weighed and declined: doubling the weight of R4
(re-ranks every name with a legal overhang) and a new "event risk" rating
(another subjective input that goes stale).

**Rule:** with `selection.entry_gate: true` in `tracking/portfolio-config.json`,
a name that qualifies to ENTER is **deferred, not cancelled**, when either:
- its newest `per-stock/{T}/context-YYYY-MM-DD.md` is older than
  `entry_gate_days` (30) or missing — research first, then buy; or
- it has a live hold in `00-master/entry-holds.json` (ticker → `reason`,
  `source`, `set`, `expires`, `review_event`).

**Holds are human-written**, in the session that writes the briefing, when the
briefing records an unresolved event the score cannot see: a new government
enforcement action, a securities case filed in the last 90 days, a guidance
cut, or a transformative transaction since the last reported quarter. Give
every hold an expiry — normally just after the next earnings report. A missing
or unreadable expiry fails closed.

**Boundary (do not widen):** the gate touches entries only. It never changes a
score, a rank, a rating, or a name already held; exits still run on the
rule-26 clock; a manual `Override=INCLUDE` bypasses it. A deferred name keeps
its rank and does not pull the next name up. Flag off reproduces prior
behavior exactly.

**Expected side effect:** when a hold expires, or a fresh briefing lands, a
still-qualifying name becomes enterable and `pending_rebalance()` turns True —
the rule-25 gate goes red until `refresh_targets.py` runs. Same design as the
rule-26 clock: red means "act", not "bug".

Code: `scripts/entry_gate.py` (pure, offline); wired in `refresh_targets.py`
at the entry branch. Tests: `tests/test_entry_gate.py` and the entry-gate
block in `tests/test_refresh_targets.py`.

### 36. Forward P/E uses the same calendar year for every company (added 2026-10-10, approved by Dom)

**Context:** yfinance `forwardPE` is price over NEXT-FISCAL-YEAR consensus EPS,
which is a different twelve months for the 69 of 214 names (32%) without a
December year-end. On a fast grower the later window flatters the multiple:
WDC, fiscal year ending early July, printed 13.1 on its fiscal-2028 estimate
against 16.1 on calendar 2027 — worth 0.6 points, and the margin that decided
whether it entered the portfolio in the 2026-10-10 review.

**Rule:** off-cycle names blend their current-year (`0y`) and next-year (`+1y`)
consensus EPS by the share of the **target calendar year** each covers; the raw
multiple is scaled by (`+1y` ÷ blended). The target is the year December-year
names are on (`fiscal_calendar.target_year`: next year from March onward, this
year in January–February while they roll). Any part of the target year beyond
the `+1y` window takes `+1y`, so names like AVGO (November year-end) are
unchanged. **The rule never lowers a multiple** — a blend that would is kept raw
and flagged (PANW: its two estimates look to be on different bases). Missing or
non-positive estimates keep the raw value, flagged. December names and all
scoring bands are untouched (rule 8 respected: an input's definition changes,
not a threshold). PEG follows the cell.

**Measured (parked workbook, 2026-10-10):** 41 multiples rise, 7 total scores
move (≤0.75 pts), one rank-15 crossing (WDC 14 → 17).

**Not covered:** three-year growth measured from a cycle trough (WDC's 27% a
year starts at the fiscal-2023 low) — same family, no mechanical fix yet.

Code: `scripts/fiscal_calendar.py` (pure), wired in
`batch_score.compute_inputs`; kept-raw reasons surface in
`refresh_objective_inputs.py`'s judgment flags. Spec:
`docs/superpowers/specs/2026-10-10-forward-pe-calendar-year-design.md`.

### 37. Scheduled reports run on this Mac; they never trade (added 2026-10-12, approved by Dom)

**Context:** the weekly scan last ran 2026-09-18 and the earnings sentinel was
retired 2026-09-22; the report-only replacements were never switched on. Before
that, every cloud-session scan from 2026-06-12 fell back to web search because
the cloud sandbox blocks Yahoo and SEC at its network proxy — so scans ran,
found news, and re-scored nothing.

**Rule:** four local desktop scheduled tasks, each a thin prompt that invokes
a project skill: `/daily-watch` (Mon–Fri 15:45 PT — the rule-31 sentinel plus a
news and filing watch on holdings ∪ top 25), `/weekly-scan` (Sat 08:00 PT),
`/rating-research` (Sun 08:00 PT, the rule-12 rotation) and `/rescore-quarterly`
(the 22nd of Feb, May, Aug and Nov at 12:00 PT, added 2026-11-02, Dom). Shared protocol:
`docs/ops/scheduled-runs.md`. They run in the main checkout on this Mac, never
in a cloud session.

- **Preflight or nothing.** `scripts/scheduled_run.py preflight` proves SEC and
  Yahoo are reachable, the checkout is a clean current `main`, GitHub is logged
  in and no earlier run's PR is open. A failure notifies and stops; a run never
  degrades to a partial report or a web-search stand-in. `scan-filings` exits
  nonzero when lookups fail — "could not look" must never read as "quiet".
  **Amendment 2026-11-06 (Dom-approved):** preflight first finishes an
  earlier run that committed its work but was cut off before merging (the
  2026-11-04 push died when the Mac slept and blocked the next two runs). It
  lands only what `land` already committed, and only on green CI. Uncommitted
  work, a draft (`land --hold`), closed or red PR still refuses.
- **Autonomy = "rescore, hold trades".** A run may write research, refresh
  objective inputs, run the scoring chain and a model event, add a rule-35
  entry hold, and merge its own PR once CI passes so the site stays current.
  It may NOT change a subjective rating (proposals go to
  `tracking/rating-proposals.md`), write a rule-15 ruling, remove or extend a
  hold, or edit rules, rubric, bands or cohorts.
- **Trades are held.** Every ticket a run generates is renamed
  `held-ticket-*` (`scheduled_run.py hold-tickets`) so the executor skips it.
  Rule 29 is unchanged; `.claude/settings.json` now denies the broker write
  tools and `execute_ticket.py --confirm` to every Claude session. The
  executor's own monthly rebalance (rule 29, 2026-10-05) is not affected.
  **Amendment 2026-10-30 (Dom-approved): held is now real, for every model
  event.** The hold had never worked: `hold-tickets` parked a ticket, then the
  next 06:35 executor run found the event uncovered and wrote a live one. The
  2026-10-30 review showed the cost: a blank WDC EPS cell, META scoring ~5.6
  points high and an RDDT buy after a 29% fall were all in live tickets, and
  only the halt stopped them. Now `on_model_event` writes `held-ticket-*` in
  every session, attended or not, and the executor's `ticket_gen` step only
  sends a reminder. A trade needs Dom: he asks in an attended session, a fresh
  `ticket-*` is generated from a new reconciliation, and it sends via his
  `--confirm` or the next 06:35 run. The first-of-month rebalance still
  generates and trades on its own (rule 29, 2026-10-05; Dom kept this
  automatic on 2026-10-30). A quote-drift retry is refused when a model event
  is newer than the ticket, because the retry rebuilds from the live Targets.
  **Amendment 2026-11-01 (Dom-approved): model events trade automatically,
  with a data check; this replaces the 2026-10-30 hold.** `on_model_event` writes
  a live `ticket-*` in every session, the next 06:35 run trades it, and
  `hold-tickets` is gone. `scripts/ticket_data_check.py` leaves a buy off the
  ticket, and the executor notifies Dom, when: revenue growth is blank; the score moved ≥5 pts in 7 days; the name
  fell ≥15% in 5 sessions; or a lookup failed. Sells and other buys still go, a
  held-back buy waits for the next ticket, and a broken check lets no buy
  through. Replayed on six past tickets it flagged the META, WDC and RDDT cases.
  It checks buys only, so an exit caused by a bad score still trades, and the
  monthly rebalance does not run it. The session stays read-only toward the
  broker, and rule 29's one order writer is unchanged.
  **Amendment 2026-11-20 (Dom-approved):** the two EPS conditions (blank EPS;
  ≥100% on revenue under 30% with no ruling) are removed with the rule-15
  change to "always write the reported number". A blank EPS cell now means a
  loss quarter, and there are no rulings to wait for.
  **Amendment 2026-11-20 (Dom): automatic tickets are OFF.** A switch,
  `execution.auto_tickets` in `tracking/portfolio-config.json`, now gates every
  automatic ticket: model events (`on_model_event`, in any session), the
  executor's 06:35 ticket step, and the first-of-month rebalance (skipped
  without stamping, so it catches up once turned back on). Set to false "until
  the data issues are sorted out": the EPS rule change, stale refreshes and
  FCF/capacity gaps moved many scores in one day. Manual tickets (Dom asks in
  an attended session) and the execute step are unchanged. Turning it back on
  is Dom's call.
- **Reporting:** a Notion page plus one notification when there is something
  to report. Every run, quiet or not, lands and merges one line in
  `tracking/scheduled-run-log.md` (Dom, 2026-10-12), so a missed run is a
  missing date.

**Amendment 2026-11-12 (Dom-approved): temporary special-situation watches.**
When one name's story moves faster than the 90-day rotation (first case: NVDA
after the CEO resignation), a temporary task runs `/special-situation {T}`: a
biweekly briefing (only when the newest is 10+ days old), one-off reviews after
key events, re-computed rating proposals, and an exit check. Same limits as
`/rating-research`: research and proposals only, no scoring chain, no rating
change. Dom retires a watch when its exit conditions (listed in the name's
`catalysts-watchlist.md`) are met; a run never disables its own task.

**Amendment 2026-11-17 (Dom-approved): one inbox for everything that needs
Dom.** Open items were reaching Dom only as counts: 47 rating proposals sat up
to a month in `tracking/rating-proposals.md`, and EPS rulings, hold expiries and
data fixes lived only in report prose. Every run now ends with the inbox step
(`docs/ops/scheduled-runs.md`, step 3b): `scripts/dom_inbox.py` collects open
proposals, holds lapsed or expiring within 10 days, and asks recorded with
`dom_inbox.py ask` (`tracking/dom-asks.json`), ranks them (portfolio-changing
and held-name items first), writes `tracking/needs-dom.md` and syncs the Notion
table "Dom inbox", where Dom ticks Approve / Decline / Discuss. `/review-inbox`
(attended) applies the ticks. Proposals expire: M1 and M2 after 14 days, the rest
after 45, and an older duplicate is superseded. Expiry rewrites only the Status
line, and `/rating-research` re-checks expired proposals on held and top-25
names. Runs still never apply a decision.

**Amendment 2026-12-14 (Dom-approved: "i should only need to be involved when my
input is actually necessary"): runs settle what they can settle.** This
replaces "never rate", the main-checkout rule and the refuse-on-unfinished-work
rule above.
- **Own folder.** Runs work in `.cache/run-checkout`, a clone reset to `main`
  each time. Preflight waits (exit 75 = run it again) for another run, the New
  York close or a data outage, up to three hours. Unfinished work is listed for
  the next run to redo, and never blocks it.
- **Ratings.** M1–M3 are measured (`momentum_ratings.py`; rubric bands
  unchanged). Other dimensions change through `apply_ratings.py` when a filing
  supports it and an independent second reading agrees. Any change that would
  alter entries or exits, and anything thin, pending, over two steps or on ANT,
  goes to Dom. Applied changes are Rating Audit rows of type `Auto`, listed in
  the weekly report, and can be undone.
- **Data.** A fix a filing settles gets made, `capacity-mw.json` included.
- **Dom decides:** what the portfolio holds, the rubric and method, the company
  list, and money. Automatic tickets stay off until Dom turns them on.
- **Site updates:** at most two a session (after the close, and when Yahoo's
  settled bar is out); a stuck update PR is rebuilt from `main`.

Rule 31's schedule and prompt are superseded by `/daily-watch`; its detection
script, state file and two-phase design are unchanged. Rule 35 amendment: a
scheduled run may ADD an entry hold (it only delays a buy); removing or
renewing one stays with Dom. The paused Hermes report-only jobs
(`automation/hermes/`) stay paused and untouched.

### 38. Layer 10 D5 measures AI adoption, not hyperscaler sales (added 2026-10-16, approved by Dom)

**Context:** D5 ("tie to the AI buildout") had supplier bands (hyperscaler revenue) for Layers 1-8, buyer bands for Layer 9 and a robotics lens for Layer 11, but none for Layer 10. Layer 10 had drifted into three readings at once: supplier-literal (WDAY/ADBE/INTU/TSLA at 1), role-based (PLTR/NOW/CRM/TEM at 3) and buyer-lens (SPCX at 5). Dom: application companies are consumers of AI at the end of the chain and will never feasibly sell to hyperscalers, so scoring them on it penalizes them for their role. The goal is exposure to businesses that understand AI and use it to grow.

**Rule:** for Layer 10, D5 reads **"is AI demonstrably working for this business?"** — bands in the rubric D5 section (Layer 10 framework). 5 = AI is a measured growth engine visible in company results; **one quarter of evidence is enough** (deliberately early: this space moves too fast to wait for two). Guards: rate measured evidence, not narrative; discount widening or acquisition-inflated metrics; demand FROM AI buyers is D1, not D5. Parallel 5-max-for-role scale per rule 23. **Supersedes** the same-day decision to keep Layer 10 on the supplier lens (TSLA D5 = 1) and the 2026-05-18 PLTR "intermediated chain" call. Known D1/D5 overlap accepted and disclosed (rule-23 P4 family). Deployed with a rule-32-C seam. Re-rate D5 with every Layer-10 subjective refresh (rule 12).

**Amendment 2026-11-21 (Dom): model makers read D5 as adoption breadth.** For Layer-10 companies whose main product is the AI model (sub-layer "Foundation models"; first case ANT), guard (c) sends all demand for the model to D1, so the adoption lens could only grade internal AI use. For these names D5 asks whether adoption is measurably broadening across paying production customers (large-customer counts, revenue share outside the top customers, multi-product use). Bands and guards are in the rubric. Conglomerates that own a lab (SPCX) stay on the adoption lens. Proposed by the independent ANT rating pass (Grok, 2026-11-21); no seam stamped, because the only affected name ranks far outside the portfolio and a seam would damp unrelated exit clocks (rule 30 amendment precedent).

### 39. Every portfolio name has a three-sentence thesis (added 2026-10-30, approved by Dom)

Section 1 of `per-stock/{T}/thesis.md` is what the site shows. For every Targets
name (`Include?=Y`) it is exactly three sentences: what the business is and its
AI role, why it is owned, and the main risk. **No dates, status notes or
heading tags** in that section. Rewriting it does not touch the file's other
sections.

**On entry:** when a name joins the Targets, write its thesis in the same
session if it has none, from the latest briefing. An existing three-sentence
thesis is left alone. `python3 scripts/portfolio_theses.py` lists gaps, and
`tests/test_portfolio_theses.py` fails the build on any, so a scheduled run
cannot land an entry without one. Writing a thesis is allowed in scheduled runs;
it changes no score.

### 40. Frontier-lab IPO momentum bypass (added 2026-12-24, approved by Dom)

**Context:** M2 (relative strength vs sector ETF) is unmeasured until a name
has 126 shared trading days (`scripts/momentum_ratings.py`; rubric default 3).
`50DMA %` stays blank until 60 valid 50-day-SMA comparisons
(`scripts/momentum_50dma.py`). ANT listed 2026-11-19 and on 2026-12-24 had 25
sessions, +61.6% vs the Day-1 close and +52.5 pp vs IGV, while M2 sat at 3
and 50DMA % was blank.

**Rule:** tickers in `scripts/momentum_bypass.py` `MOMENTUM_BYPASS_TICKERS`
skip those floors once they have `MIN_BYPASS_DAYS` (10) trading days.
- **M2:** total return from the Day-1 close through the latest close, minus
  the sector ETF over the same dates (IGV for Layer 10). Same bands. Once
  126 shared days exist, the standard six-month window resumes.
- **50DMA %:** until 60 valid 50-day-SMA comparisons exist, the share of
  sessions after Day 1 whose close is above the expanding mean of closes
  from Day 1. Day 1 equals that mean, so it is not counted. Same 0–100
  scale and bands. Flagged as a short-window proxy. Once the 60-day floor
  is met, the standard metric resumes.
- **Set:** `ANT` now. OpenAI is private as of 2026-12 (targeting 1H 2027);
  add its ticker to the set in the IPO session so scheduled runs follow
  this rule automatically. Other recent IPOs keep the normal floors.
- **CONFLICTED unchanged:** `apply_ratings.CONFLICTED = {"ANT"}` still
  blocks automated writes of ANT's subjective ratings. A scheduled run
  measures ANT's 50DMA % (objective) and leaves M2 for Dom.

No rule-32-C seam: the only live name is ANT, far outside the portfolio,
and a seam would damp unrelated exit clocks (rule 30 amendment precedent).

### 41. Frontier Lab Sleeve (added 2026-12-24, approved by Dom)

**Context:** ANT is the first listed foundation-model lab. After the rule-40
momentum bypass its AI Score is 90 and Growth Score is 71.7, but Total Score
ranks it far outside the Top 25 because Value is expensive on a recent IPO.
Dom added a sleeve so a listed lab can be owned for AI and growth without
waiting for the composite rank, and lifted ANT's 2027-03-15 entry hold the
same day so ANT enters now.

**Rule:** names whose Watchlist Layer contains `Foundation models` (today
`ANT`; OpenAI once it lists) may occupy up to **2 extra slots** beside the
Top 25. Live switch and floors: `tracking/portfolio-config.json`
`frontier_lab_sleeve`. Code: `scripts/frontier_lab_sleeve.py`, wired in
`refresh_targets.py`.

- **Entry:** AI Score >= 85 AND Growth Score >= 70, tradable (rule 30), and
  the rule-35 entry gate clear (fresh briefing, no live `entry-holds.json`
  row). If more than 2 qualify, rank by AI Score desc, then Total Score desc.
- **Hold / exit:** a sleeve hold outside the Top 25 ignores rank-based exit
  clocks. It leaves the sleeve only if AI Score < 80 OR Growth Score < 60.
  If the name later ranks into the Top 25 on its own, ordinary rank rules
  apply. Dead, untradable, and Override=EXCLUDE still exit immediately.
- **Sizing:** equal weight with the Top 25, `100 / N` across every included
  name (26 names ≈ 3.85% with ANT; 27 ≈ 3.70% once a second lab lists).
  `max_positions = 30` still binds.
- **Unchanged:** Top-25 entry/exit ranks, the rule-26 clock for non-sleeve
  names, MODEL_TOP25 / VQR shadows (still pure rank), and
  `apply_ratings.CONFLICTED = {"ANT"}`.

**ANT hold lift (Dom, 2026-12-24):** ANT is removed from
`00-master/entry-holds.json`. The unresolved designation, FTC CID, IPO
recapitalization, and later state AG suit stay in the briefing; they no
longer block this entry.

No rule-32-C seam: adding ANT does not start or confirm any Top-25 exit
clock, and a seam would damp unrelated clocks (rule 30 amendment precedent).

## Common tools and libraries (pre-approved for installation)

```bash
pip install yfinance pandas openpyxl requests beautifulsoup4 lxml
```

For 13F XML parsing, use `lxml`. For HTML scraping (IR pages), use `beautifulsoup4`. For Excel, use `openpyxl` (NOT pandas to_excel — it strips formulas).

## Subagent patterns

When running batch tasks (e.g., score 10 new tickers), prefer parallel subagents over sequential. Each subagent handles one ticker end-to-end, writes its row to the spreadsheet, returns. The orchestrator merges results.

Exception: when scraping rate-limited sources (SEC EDGAR, yfinance backend), serialize to avoid throttling.

## Portfolio site (added 2026-06-10)

A password-gated static site for close friends: `site/` on Cloudflare Pages,
deployed by `.github/workflows/deploy-site.yml` on push to `main`.

- **Privacy boundary:** `scripts/export_site_data.py` is the ONLY path from
  repo data to `site/data/`. All dollars are scaled to a $10,000 notional
  base; real capital, share counts, and cost basis are excluded by design.
  `tests/test_export_site_data.py::test_privacy_no_real_dollars_anywhere` is
  the regression gate — never weaken it.
- **Performance series:** `daily-refresh.yml` is the sole scheduled writer of
  `tracking/performance-series.json`. It rebuilds with `track_performance.py
  --series-only`, validates the full suite, and creates or updates the scoped
  `automation/performance-series` PR instead of pushing `main`. It explicitly
  dispatches CI on the exact PR head; the required `test` check must pass before
  auto-merge. Because a `GITHUB_TOKEN` merge does not trigger another workflow,
  it then explicitly dispatches `deploy-site.yml` on the verified merge SHA.
  **Post-close timing (2026-10-13):** Dom wants the day's result on the site
  right after the close. GitHub cron runs hours late, so
  `launchd/com.dom.aistocks.site-refresh.plist` dispatches the workflow at
  13:10/13:40 PT; `portfolio_model._adjusted_closes` fills the newest session
  from Yahoo's official close (its daily bar lands ~21:30 ET). The cron slots
  stay as idempotent backstops; the last one fails red if the series is still
  behind (`scripts/series_freshness.py --strict`). `performance-log.md`
  remains attended. See `docs/ops/scheduled-automation-v1.md`.
- **Scan links:** `tracking/notion-scan-links.json` maps scan dates to Notion
  URLs; the Cowork weekly routine appends to it.
- The spec lives at `docs/superpowers/specs/2026-06-10-portfolio-site-design.md`.

## What I'm NOT trying to optimize for

- Speed of single ticker analysis (10 minutes per name is fine)
- Comprehensive coverage of all stocks ever (no hard cap — Dom raised the old ~150 ceiling 2026-08-02 with the Layer-11 build-out; ~214 as of that date. Coverage breadth is fine; what matters is every rated name stays research-backed per rule 12)
- Real-time prices (15-min delay is fine)
- Beating the market on a daily/weekly basis

What I AM trying to optimize for:
- Independent conviction on every position
- Catching thesis breaks before consensus
- Identifying upstream/under-followed names
- A repeatable process I can run for years

## Output style

- Tables and bullet lists when summarizing data
- Prose when explaining reasoning
- One-line citations inline, not footnotes
- No filler ("As an AI..." etc.)
- Markdown headings for any output longer than 3 paragraphs

## When in doubt

- **Read the actual 10-K** rather than relying on yfinance summaries.
- **Ask before destructive operations.** Deleting files, overwriting whole sections of thesis.md, rebuilding spreadsheets — confirm first.
- **Default to skepticism** about consensus narratives. The thesis is that most investors are pricing this wrong; act accordingly.

## Self-improvement loop

Everything from here to the end of this file applies ONLY to the improvement loop
(`/audit`, `/loop`, the evaluator). It does not change any rule above, and scheduled
research runs ignore it.

### Goals
Improve the system's plumbing so it can run for years without Dom watching it.
- **Pipeline reliability:** scheduled runs, data refreshes, the site and its alerts must not fail silently or report "quiet" when they could not look.
- **Research quality:** better tooling for catching thesis breaks, stale inputs and missing evidence. Tooling only: the loop never decides what a score or rating should be.
- Audience: Dom, and the friends who read the site.

### Off-limits
The loop must never change any of these. `.claude/off-limits.txt` is the checkable list of paths; if a change needs one, put it in Needs Dom and leave it undone.
- **Scoring and methodology:** bands, weights, cohorts, rubric, ratings, rulings, holds, the code that computes scores or positions, the workbooks, and tracking data.
- **Order path:** ticket generation, the executor, broker login, reconciliation, launchd jobs, `tracking/live/`, and the permission rules in `.claude/settings.json`.
- **Privacy gates:** the site exporter, the privacy tests and sanitizers, and the site password worker.
- **Rules:** existing CLAUDE.md text. The loop may only add one-line rules under "Loop rules" below.
- **Tests:** add them freely, but never delete, skip or loosen an existing one.
- **The repository is public.** Never read `tracking/live/`, and never call a Robinhood tool. Never write real dollars, share counts or account details into any file, IMPROVEMENTS.md included.

### Commands
Run from the worktree root. All verified 2026-11-01.
- Install: `pip install -r requirements.txt -r requirements-test.txt`
- Test: `python3 -m pytest tests -q` (about 10 seconds)
- Syntax check: `python3 -m compileall -q scripts`
- Build the site data: `python3 scripts/export_site_data.py && python3 scripts/check_site.py`
- Site check at 375px and 1280px: `/Users/dom/Hermes/projects/ai-stocks/.venv/bin/python .claude/site_smoke.py`
- Off-limits check, must print nothing: `git status --porcelain -uall | cut -c4- | grep -E -f .claude/off-limits.txt`
- Dev server: `python3 -m http.server 8788 --directory site`, then http://localhost:8788
- Not set up: no linter, no type-checker. `site/_worker.js` (the password gate) does not run on the local server.

`tests/test_targets_reweight_gate.py` can go red on its own when an exit clock or entry hold comes due. That is rule 25 asking Dom's pipeline to act, not a defect. Leave it red and do NOT run `refresh_targets.py` to clear it.

### Self-improvement workflow
- Backlog lives in IMPROVEMENTS.md (Open / Needs Dom / Done / Rejected). The loop never works Needs Dom items; Dom approves them for an attended session.
- /audit refills the backlog. The evaluator subagent verifies work before it is checked off.
- Work happens on the `improvements` branch only, in `/Users/dom/Hermes/projects/ai-stocks-worktrees/improvements`, never in the main checkout (scheduled runs refuse to start unless it is a clean `main`). Never push. Never commit to main.
- Stage files by explicit path (`git add -A` and `git add .` are denied).
- Never delete a file. Record the proposal under the item and leave the decision to Dom.
- Never run a script that writes project data: `refresh_*`, `recalc_watchlist.py --sync`, `track_performance.py`, `earnings_sentinel.py`, `scheduled_run.py`, or anything under Off-limits.
- When a mistake happens twice, add a one-line rule under "Loop rules" below.

### Loop rules

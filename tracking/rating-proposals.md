# Rating proposals

Written by the scheduled runs (CLAUDE.md rule 37). A proposal changes nothing
until Dom approves it in a session; the approving session applies the rating,
appends the Rating Audit row, re-scores, and edits the entry's `Status:` line
to `APPROVED {date}` or `DECLINED {date}`. Newest at the bottom.

## 2026-10-18 — ANET — D2 Supply Chain Position 5 → 4  (confidence Med)
Event: IDC Q2 2026 Ethernet switch tracker: data-center share NVIDIA 20.4%, Arista 18.7%, Cisco 18.2%; segment +64.5% vs Arista +37.6% (https://www.idc.com/resource-center/blog/). The Q2 10-Q (2026-08-05) MD&A attributes the GM decline 65.2%→62.9% to 'an increased proportion of our sales to large end customers who generally receive higher discounts'. Source: per-stock/ANET/context-2026-10-18.md.
Why: Band 4 'Upstream with 2-4 viable competitors. Pricing stable to firming. Tight capacity.' The band-5 premise in the 2026-05-18 rationale ('Cisco doesn't compete here') is contradicted by IDC: there are three near-equal vendors and price concessions go to the largest buyers, so 'pricing power demonstrable' is not met. Capacity is still tight.
Effect if approved: Total 79.40 → 78.40, rank 8 → 9 (MU 9→8); membership change: no. Computed on a scratch copy of the workbook (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-11-19 via inbox, applied

## 2026-10-18 — ANET — R2 Geographic Risk 4 → 5  (confidence Med)
Event: Q2 2026 10-Q (2026-08-05) geographic split: Americas ~76%, EMEA 14.4%, APAC 8.6%; no material China revenue or export-control restriction found.
Why: Band 5 'no single geographic or trade-policy shock plausibly impairs >10% of revenue'. Worst plausible shock: an APAC disruption, exposing ~8.6% of revenue. Band 4 requires shipment concentration >25% to a risk geography, which does not exist. The 2026-05-18 rationale ('Global; minimal export-control exposure') named no shock, which the 2026-06-12 rubric revision requires.
Effect if approved: Total 79.40 → 80.15, rank 8 → 6; membership change: no. Computed on a scratch copy of the workbook (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-11-19 via inbox, applied

## 2026-10-18 — ANET — M2 Relative Strength 3 → 2  (confidence Med)
Event: yfinance adjusted closes, 126 trading days 2026-04-17 → 2026-10-16: ANET +7.8% vs SMH +16.3% = −8.5pp (the 2026-10-06 audit basis). The 3-month read (from 2026-07-20) is +7.9pp, which would be band 4.
Why: Band 2 'Underperforming sector by 5-20%' on the ~6-month basis the 2026-10-06 mechanical re-measure used. Medium confidence because the two windows the rubric allows disagree.
Effect if approved: Total 79.40 → 78.90, rank 8 → 8; membership change: no. Computed on a scratch copy of the workbook (recalc percentile mode), single change in isolation.
Status: EXPIRED 2026-11-17 — 30 days old, past the 14-day limit for M2; /rating-research re-checks it if the name is held or top 25 (dom_inbox expire)

## 2026-10-18 — FIX — M2 Relative Strength 4 → 2  (confidence High)
Event: yfinance adjusted closes, 126 trading days 2026-04-17 → 2026-10-16: FIX −12.7% vs XLI −2.8% = −9.9pp; 3-month −15.9% vs −5.6% = −10.3pp. FIX fell ~13% from 9/30 ($1,654) to 10/16 ($1,439) with no company news found (GuruFocus 10/15; Erste downgrade to Hold per stockanalysis.com).
Why: Band 2 'Underperforming sector by 5-20%' on both windows. Q3 results land 2026-10-22, so this reading may move within the week.
Effect if approved: Total 81.44 → 80.44, rank 5 → 5; membership change: no. Computed on a scratch copy of the workbook (recalc percentile mode), single change in isolation.
Status: EXPIRED 2026-11-17 — 30 days old, past the 14-day limit for M2; /rating-research re-checks it if the name is held or top 25 (dom_inbox expire)

## 2026-10-18 — SNDK — D1 AI Revenue % 3 → 4  (confidence Med)
Event: FY26 10-K (2026-08-17) Item 7: datacenter $5,153M of $20,248M revenue = 25.4%; FQ4 8-K (2026-08-05) Ex.99.1: datacenter $2,977M of $8,965M = 33.2%. MD&A attributes the growth to AI infrastructure.
Why: Band 4 '25-50%. Strong AI exposure that's a major growth driver'. The 2026-06-10 cut to 3 was made when datacenter was ~14.5% of revenue; it has since more than doubled as a share. Caveat: not all datacenter revenue is AI; after a 10-25% haircut FY26 sits ~19-23% and Q4 ~25-30%, so the case rests on the run-rate.
Effect if approved: Total 81.90 → 82.90, rank 3 → 2 (TSM 2→3); membership change: no. Computed on a scratch copy of the workbook (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-11-19 via inbox, applied

## 2026-10-18 — SNDK — R1 Customer Concentration 4 → 5  (confidence Med)
Event: FY26 10-K: no customer >10% of revenue in FY24-FY26; top 10 customers = 44%.
Why: Band 5 'Diversified. No customer >15% of revenue.' The 2026-05-18 rationale itself said 'Diversified', which is the band-5 text. Forward caveat: 8 long-term-agreement customers take >50% of FY27 bits, so one could cross 15% in FY27; re-check at the 10/29 print.
Effect if approved: Total 81.90 → 82.65, rank 3 → 2; membership change: no. Computed on a scratch copy of the workbook (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-11-19 via inbox, applied

## 2026-10-18 — SNDK — R2 Geographic Risk 4 → 3  (confidence Med-Low)
Event: FY26 10-K geographic note (ship-to basis): China $4,503M + Hong Kong $5,126M = ~47% of $20,248M revenue; assembly/test in Shanghai via related-party ventures.
Why: Band 3 'Two legs. Shipment concentration PLUS China/trade-policy overhang (current or plausible restrictions)'. Worst plausible shock: a Chinese procurement ban on a US memory supplier (the 2023 Micron precedent), exposing up to ~47% of ship-to revenue. Mitigants: ship-to is not end demand, no restriction exists today, and the wafer fabs are in Japan. The 2026-05-18 rationale named no shock or exposure %.
Effect if approved: Total 81.90 → 81.15, rank 3 → 5; membership change: no. Computed on a scratch copy of the workbook (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-11-19 via inbox, applied

## 2026-10-18 — MSFT — M2 Relative Strength 5 → 4  (confidence High)
Event: yfinance adjusted closes, 126 trading days 2026-04-17 → 2026-10-16: MSFT +25.6% vs SPY +8.0% = +17.6pp (SPY is the benchmark named in the 2026-10-06 audit row, which read +24.8pp).
Why: Band 4 'Outperforming sector by 5-20%'. The 3-month read is far stronger (+29.7pp vs QQQ), mostly the 7/30 post-earnings gap.
Effect if approved: Total 79.79 → 79.29, rank 6 → 8; membership change: no. Computed on a scratch copy of the workbook (recalc percentile mode), single change in isolation.
Status: EXPIRED 2026-11-17 — 30 days old, past the 14-day limit for M2; /rating-research re-checks it if the name is held or top 25 (dom_inbox expire)

## 2026-10-18 — MSFT — M3 Insider Activity 4 → 5  (confidence High)
Event: EDGAR Form 4, accession 0000789019-26-000028 (filed 2026-02-18): director John W. Stanton, code P, 5,000 shares @ $397.35 ≈ $1.99M. Officer sales in Sept 2026 were 10b5-1 (routine).
Why: Band 5 'any single open-market buy >$1M discretionary' (decision procedure step 1, single-buyer path). The 2026-06-12 audit row rated 4 pending exactly this dollar-size check. The buy ages out 2027-02-18.
Effect if approved: Total 79.79 → 80.29, rank 6 → 6; membership change: no (with the M2 proposal too: 79.79, rank 6). Computed on a scratch copy of the workbook (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-11-19 via inbox, applied

_All nine 2026-10-18 proposals together: ANET 79.40→78.65 (rank 8→9), FIX 81.44→80.44 (5), SNDK 81.90→82.90 (3→2), MSFT 79.79→79.79 (6). No membership change. Ratings that hold, per name, are listed in each per-stock/{T}/context-2026-10-18.md Section 6 and addendum._

## 2026-10-27 — CRDO — M2 Relative Strength 5 → 2  (confidence High)
Event: yfinance adjusted closes, 126 trading days 2026-04-28 → 2026-10-27: CRDO +0.2% vs SMH +13.4% = −13.2pp; 63 days (from 2026-07-29): −6.4% vs +10.5% = −16.9pp. Two drawdowns: −20.0% on 2026-09-02 after Q1 FY27 (GAAP EPS and FCF light; TIKR 2026-10-20) and −21.6% in the week of Oct 12–16 during a semis selloff (TIKR). Briefing: per-stock/CRDO/context-2026-10-27.md.
Why: Band 2 'Underperforming sector by 5-20%' on both windows. The 5 dates from before both drawdowns.
Effect if approved: Total 81.58 → 80.08, rank 5 → 5; membership change: no. Computed on a scratch copy of the workbook (recalc percentile mode), single change in isolation.
Status: EXPIRED 2026-11-17 — 21 days old, past the 14-day limit for M2; /rating-research re-checks it if the name is held or top 25 (dom_inbox expire)

## 2026-10-27 — GOOGL — M2 Relative Strength 4 → 2  (confidence High)
Event: yfinance adjusted closes, 126 trading days 2026-04-28 → 2026-10-27: GOOGL −7.9% vs QQQ +9.9% = −17.8pp (vs SPY +8.6%: −16.5pp); 63 days: −4.4% vs QQQ +9.0% = −13.4pp.
Why: Band 2 'Underperforming sector by 5-20%' on both windows and either benchmark. Q3 results land 2026-10-28 after the close, so this reading may move within days.
Effect if approved: Total 71.58 → 70.58, rank 26 → 29 (tradable); membership change: no (GOOGL is not held and sits under an entry hold to 2026-11-05). Computed on a scratch copy of the workbook (recalc percentile mode), single change in isolation.
Status: SUPERSEDED 2026-11-17 by the 2026-11-01 proposal (dom_inbox expire)

## 2026-10-27 — NVDA — M2 Relative Strength 1 → 2  (confidence High)
Event: yfinance adjusted closes, 126 trading days 2026-04-28 → 2026-10-27: NVDA +2.3% vs SMH +13.4% = −11.1pp; 63 days: +14.6% vs +10.5% = +4.1pp.
Why: Band 2 'Underperforming sector by 5-20%' on the 6-month window the band names; band 1 needs a >20pp lag. The 3-month read (band 3) is better still, so 1 overstates the lag.
Effect if approved: Total 83.87 → 84.37, rank 2 → 2; membership change: no. Computed on a scratch copy of the workbook (recalc percentile mode), single change in isolation.
Status: SUPERSEDED 2026-11-12 (re-computed on current data below)

## 2026-10-27 — NVDA — M1 EPS Revisions 4 → 5  (confidence Med)
Event: yfinance eps_trend/eps_revisions pulled 2026-10-27: next-FY (+1y) EPS consensus $15.91 vs $12.81 90 days ago (+24%) and $15.68 30 days ago; 7 up / 0 down in 30 days on +1y, 2 up / 0 down on current FY. Q2 FY27 beat and Q3 guide of $108B above ~$104.2B consensus (8-K 2026-08-26; Webull recap). Current-quarter estimate had 1 down revision in 7 days.
Why: Band 5 'Multiple upward revisions. Beat-and-raise pattern. Consensus moving higher.' The 2026-05-18 audit held 4 because +1y was up only 15% with 4 up / 0 down ('not loud'); today's +24% matches ALAB's band-5 precedent (+28%). Caveat: most of the move came 60–90 days ago, around the August print; the last 30 days are flatter.
Effect if approved: Total 83.87 → 84.37, rank 2 → 2; membership change: no (with the M2 proposal too: 84.87, rank 2). Computed on a scratch copy of the workbook (recalc percentile mode), single change in isolation.
Status: SUPERSEDED 2026-11-12 (re-computed on current data below)

## 2026-10-27 — ALAB — R2 Geographic Risk 5 → 3  (confidence Med)
Event: 10-Q Q2 2026 (filed 2026-08-05) Note 2, revenue by billing location: China 38.9%, Singapore 29.0%, Taiwan 27.0%, US 1.4%. The 2026-05-18 audit basis for 5 was 'Mostly US, some Taiwan', which the filing contradicts.
Why: Band 3 'Two legs. Shipment concentration PLUS China/trade-policy overhang (current or plausible restrictions)'. Worst plausible shock: a China/Taiwan trade or export restriction on shipments to ALAB's contract manufacturers, exposing up to ~66% of billed revenue (38.9% + 27.0%). Mitigants: billing location is the contract manufacturer's, not where the chips are deployed, and no restriction bites today. The 67% of PP&E in Taiwan is small lab/test equipment, not an asset leg. Consistent with the SNDK proposal of 2026-10-18 (47% China/HK ship-to → 3) and the AMD/AMAT anchors.
Effect if approved: Total 75.80 → 74.30, rank 12 → 14 (RDDT and WDC each move up one); membership change: no (exit is below rank 18). Computed on a scratch copy of the workbook (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-11-19 via inbox, applied

_All five 2026-10-27 proposals together: NVDA 83.87→84.87 (rank 2), CRDO 81.58→80.08 (5), ALAB 75.80→74.30 (12→14), GOOGL 71.58→70.58 (26→29). No membership change. Ratings that hold, per name, are listed in each per-stock/{T}/context-2026-10-27.md Section 6. Flagged, not proposed: ALAB M3 2→3 (12-month Form 4 pull shows 0 buys, 171 10b5-1 sales and 38 discretionary sales worth ~$54M, mostly 2025-11-17, which ages out 2026-11-17; the 2 rested on a tiebreaker the decision procedure no longer has, but band 2 vs 3 needs the discretionary sales sized as % of holdings, which was not done); ALAB and CRDO R1 basis (direct contract-manufacturer customer vs end customer: ALAB 29% direct, CRDO 43% direct / 33% largest end customer; a rubric question for Dom, not new data); NVDA R4 (Hu v. NVIDIA 5:26-cv-05496 substance unread)._

## 2026-10-29 — RDDT — R5 Disruption Risk 2 → 1  (confidence Low)
Event: Q3 2026 shareholder letter (8-K Ex-99.2, acc. 0001713445-26-000114, 2026-10-29): search referral traffic "down meaningfully in Q3, with the decline accelerating later in the quarter"; October losing >1M search referrals a week on average; the company says total DAUq "could fall in Q4, by a low-double-digit percentage" from 130M; US DAUq −2% YoY.
Why: Band 1 = AI-native tools can directly produce the core output AND active erosion is visible (funnel/share loss). AI search answers now substitute for the click to a Reddit thread for logged-out users, and the company has quantified the funnel loss for the first time. Band 2 ('no active erosion yet') no longer describes it. Against (why confidence is Low): revenue +53% with pricing up, Q4 guide still ~+40%, and logged-in/app users — over 80% of monetization — grew sequentially, so erosion is in the funnel, not yet in revenue.
Effect if approved: Total 75.53 → 74.78, tradable rank 13 → 14 (WDC moves up one); membership change: no. Computed on a scratch copy of the workbook (recalc percentile mode), single change in isolation, before the 2026-10-30 re-score.
Status: APPROVED by Dom 2026-10-30, applied

## 2026-11-01 — MU — M3 Insider Activity 3 → 5  (confidence High on facts, Med on weight)
Event: Form 4 (acc. 0002058769-26-000002, filed 2026-01-15, raw XML checked): director Teyin M. Liu bought 23,200 shares in code-P open-market trades on 2026-01-13/14 at $336.63–337.50, about $7.82M, 10b5-1 box false. The 2026-09-08 briefing's "no open-market buys" covered only the August window.
Why: Decision procedure step 1 and band 5: a lone discretionary open-market buy above $1M. Against: Sadana (23.4%) and Gomo (29.0%) discretionary selling would be band 2 without the buy, and the procedure stops at step 1. The buy leaves the 12-month window 2027-01-14. Briefing: per-stock/MU/context-2026-11-01.md.
Effect if approved: Total 88.62 → 89.62, rank 1 → 1; membership change: no. Computed on a scratch copy of the workbook (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-11-19 via inbox, applied

## 2026-11-01 — MU — R1 Customer Concentration 3 → 5  (confidence High)
Event: 10-K filed 2026-10-09, revenue note: "No customer accounted for 10% or more of total revenue in 2026"; one customer was 17% in FY2025.
Why: Band 5 'Diversified. No customer >15% of revenue.' The 3 predates the full-year disclosure. Against: demand is correlated across hyperscalers, but the band scores single-customer share.
Effect if approved: Total 88.62 → 90.12, rank 1 → 1; membership change: no. Scratch copy, single change in isolation.
Status: APPROVED by Dom 2026-11-19 via inbox, applied

## 2026-11-01 — MU — R4 Regulatory/Litigation Risk 3 → 2  (confidence Med)
Event: 10-K filed 2026-10-09, contingencies note: DRAM price-fixing class action against Micron, Samsung and SK hynix (N.D. Cal., filed 2026-06-25; a similar Hawaii complaint 2026-07-17) seeking treble damages for a period from 2022-10-26; YMTC patent suits in several countries, with a Munich order against accused 3D NAND in Germany under appeal (briefing, Section 2). All allegations; no loss estimate. Offsets: Netlist settled, the securities case is closed.
Why: Band 2 'Material litigation or active regulatory investigations.' The antitrust case targets the price rise behind FY26 results and the patent suits pertain to substantially all products, which no longer reads as band 3 'immaterial'. Band 1 not reached: private complaint at the pleading stage, no government probe found. litigation_check.py was skipped (HTTP 401).
Effect if approved: Total 88.62 → 87.87, rank 1 → 1; membership change: no. Scratch copy, single change in isolation.
Status: SUPERSEDED 2026-11-17 by the 2026-11-16 proposal (dom_inbox expire)

## 2026-11-01 — GOOGL — M2 Relative Strength 4 → 2  (confidence High on XLC; benchmark is Dom's call)
Event: Yahoo adjusted closes to 2026-10-30, after the −12.6% fall on 2026-10-29: 126 days −27.4% vs XLC −13.9% = −13.4pp; 63 days −25.0% vs −10.0% = −15.1pp. On QQQ: −30.0pp and −23.8pp. Replaces the numbers in the 2026-10-27 proposal, same band.
Why: Band 2 'Underperforming sector by 5-20%' on XLC, the basis Dom held 2026-10-10. On QQQ it is band 1. XLC is itself heavy in Alphabet and Meta, so it flatters GOOGL; the rubric names no benchmark for this name. Briefing: per-stock/GOOGL/context-2026-11-01.md.
Effect if approved: Total 72.08 → 71.08, rank 26 → 30 (tradable); membership change: no (not held). At 1 instead (QQQ basis) the fall would be 1.5 points. Scratch copy, single change in isolation.
Status: EXPIRED 2026-11-17 — 16 days old, past the 14-day limit for M2; /rating-research re-checks it if the name is held or top 25 (dom_inbox expire)

## 2026-11-01 — GOOGL — M1 EPS Revisions 4 → 3  (confidence Low)
Event: Yahoo EPS trend 2026-11-01: Q4 $3.35 → $3.21 (−4.0%) and Q1 2027 $3.44 → $3.34 (−2.7%) over 30 days; FY2027 $14.95 → $14.84 (−0.8%), still +0.5% over 90 days. The FY2026 drop of $0.89 equals the Q3 miss, so it is the print replacing an estimate, not a forward cut. 30-day counts still lean up, mostly before the print.
Why: Band 3 'Stable estimates. Neutral revision trend.' Levels point to band 2, counts to band 4. Low confidence: post-print revisions may not be fully in the data yet.
Effect if approved: Total 72.08 → 71.58, rank 26 → 26; membership change: no. With M2 too: 70.58, rank 30. Scratch copy, single change in isolation.
Status: EXPIRED 2026-11-17 — 16 days old, past the 14-day limit for M1; /rating-research re-checks it if the name is held or top 25 (dom_inbox expire)

## 2026-11-01 — SPCX — D5 AI Adoption 5 → 4  (confidence Med)
Event: Q3 10-Q (filed 2026-10-22): Customer B, in the SI segment, is 34.5% of revenue, up from under 10% a year ago; Cursor added $608M from acquisition; Grok Bot has 800,000 paid weekly users with no revenue figure.
Why: Rule 38 asks if the company's own AI use is working. Guard (c) says demand from AI buyers is D1, and compute rental is that demand; guard (b) discounts acquired businesses. What remains fits band 4, a disclosed AI product with results moving the same way. Against: Dom set 5 on 2026-10-16 deliberately early, and Cursor and Grok Bot are growing fast. Briefing: per-stock/SPCX/context-2026-11-01.md, Section 6.
Effect if approved: Total 60.34 → 59.34, rank 101 → 110; membership change: no. Scratch copy, single change in isolation.
Status: APPROVED by Dom 2026-11-19 via inbox, applied

## 2026-11-01 — SPCX — M1 EPS Revisions 4 → 5  (confidence Med)
Event: Yahoo EPS trend 2026-11-01: next-year EPS $0.57 → $4.03 over 90 days and $1.86 → $4.03 over 30, with 4 up and 0 down in 30 days. Q3 EPS $0.35 vs $0.16 estimate. About $1.49B of Q3 net income was one-time (10-Q Notes 7, 8, 15).
Why: Band 5 'Multiple upward revisions. Beat-and-raise pattern. Consensus moving higher.' Against: few analysts, and the current-quarter estimate slipped $0.46 → $0.38 in 7 days.
Effect if approved: Total 60.34 → 61.00, rank 101 → 100; membership change: no. Scratch copy, single change in isolation.
Status: EXPIRED 2026-11-17 — 16 days old, past the 14-day limit for M1; /rating-research re-checks it if the name is held or top 25 (dom_inbox expire)

## 2026-11-01 — SPCX — R4 Regulatory/Litigation Risk 3 → 2  (confidence Med)
Event: Q3 10-Q, legal note: Virginia AG notice of violation 2026-10-19 (contemplating suit over Grok images); NAACP Clean Air Act case with a pending injunction motion against the Colossus II turbines; $350M accrued current and $399M other liabilities for litigation losses at 2026-09-30. California AG investigation (Bloomberg, 2026-01-14).
Why: Band 2 'Material litigation or active regulatory investigations.' The 3 rested on structural FAA/FCC exposure and governance, not active government action. Band 1 not reached: no suit by an AG yet. litigation_check.py was skipped (HTTP 401).
Effect if approved: Total 60.34 → 59.59, rank 101 → 109; membership change: no. Scratch copy, single change in isolation.
Status: APPROVED by Dom 2026-11-19 via inbox, applied

## 2026-11-01 — POWL — M2 Relative Strength 5 → 1  (confidence High)
Event: Yahoo adjusted closes to 2026-10-30: 126 days −43.2% vs XLI −2.7% = −40.5pp; 63 days −28.9% vs −8.4% = −20.5pp.
Why: Band 1 'Lagging sector by >20%' on both windows. The 5 dates from 2026-05-18. Briefing: per-stock/POWL/context-2026-11-01.md.
Effect if approved: Total 69.11 → 67.11, rank 38 → 52; membership change: no. Scratch copy, single change in isolation.
Status: EXPIRED 2026-11-17 — 16 days old, past the 14-day limit for M2; /rating-research re-checks it if the name is held or top 25 (dom_inbox expire)

## 2026-11-01 — POWL — M1 EPS Revisions 4 → 3  (confidence High)
Event: Yahoo EPS trend 2026-11-01: 90 days FY $5.45 → $5.37, current quarter $1.60 → $1.56, next quarter $1.21 → $1.27, next year $6.66 → $6.82. 30-day counts FY 2 up / 2 down.
Why: Band 3 'Stable estimates. Neutral revision trend.' Moves offset.
Effect if approved: Total 69.11 → 68.61, rank 38 → 38; membership change: no. Scratch copy, single change in isolation.
Status: EXPIRED 2026-11-17 — 16 days old, past the 14-day limit for M1; /rating-research re-checks it if the name is held or top 25 (dom_inbox expire)

## 2026-11-01 — POWL — M3 Insider Activity 3 → 2  (confidence Med)
Event: Form 4 XML, 2025-12 to 2026-10: no open-market buys. Second-tier officers (including VP R&D W. Mauney) sold 27–54% of their stakes outside plans, about $5.8M together. CEO and CFO sold under plans only. The parser's $58.2M "discretionary" figure is overstated: $35.0M is T. Powell exchange-fund transfers.
Why: Band 2 'Discretionary selling 15-30% of holdings ... across multiple executives', read down from band 1 because the top officers did not sell discretionarily and the dollars are small. The rubric has no precedent for this split. Seller table in the briefing, Section 2.
Effect if approved: Total 69.11 → 68.61, rank 38 → 38; membership change: no. Scratch copy, single change in isolation.
Status: APPROVED by Dom 2026-11-19 via inbox, applied

## 2026-11-01 — POWL — D1 AI Revenue 4 → 3  (confidence Med)
Event: 10-Q filed 2026-08-04, revenue by market: commercial and other industrial $171.4M of $859.5M for nine months (19.9%), 24.5% in FQ3. Data center is a subset of that line. Backlog share is 40%.
Why: Band 3, 10–25% of revenue. The 4 is a forward claim from backlog; it returns if reported data-center revenue clears 25%.
Effect if approved: Total 69.11 → 68.11, rank 38 → 41; membership change: no. Scratch copy, single change in isolation.
Status: APPROVED by Dom 2026-11-19 via inbox, applied

## 2026-11-01 — POWL — D4 Capacity Expansion 5 → 4  (confidence Med)
Event: 10-Q filed 2026-08-04 and FQ3 call: footprint +20% and backlog $2.4B, but capex about 1.2% of revenue and the $70–100M greenfield plant is not committed.
Why: Band 4 'Active expansion in progress.' Band 5 needs a major funded multi-year buildout, and the rubric warns that announced is not committed. Returns to 5 if the greenfield is committed.
Effect if approved: Total 69.11 → 68.11, rank 38 → 41; membership change: no. Scratch copy, single change in isolation.
Status: APPROVED by Dom 2026-11-19 via inbox, applied

## 2026-11-01 — POWL — D5 Hyperscaler Exposure 4 → 2  (confidence Low)
Event: The $400M+ order is a neocloud campus, customer unnamed (Fool FQ2 transcript, 2026-05-05), about 17% of backlog. No hyperscaler is named or quantified in the 10-Q.
Why: Band 2 'Indirect exposure'. Band 4 needs an anchor at 15–30% of revenue. Band 3 applies if a hyperscaler end-user is shown for the other large orders, which are undisclosed. The FY2026 10-K may settle this.
Effect if approved: Total 69.11 → 67.11, rank 38 → 52; membership change: no. Scratch copy, single change in isolation.
Status: APPROVED by Dom 2026-11-19 via inbox, applied

## 2026-11-01 — POWL — R2 Geographic Risk 4 → 5  (confidence Med)
Event: 10-Q filed 2026-08-04, segment note: Canada 10.1% of nine-month revenue, 7.7% in FQ3, $31.4M of assets. No risk-geography concentration, no China leg.
Why: Band 5. Worst plausible shock: US-Canada trade friction, 10.1% of revenue exposed, and a shock would not impair all of it. Borderline on the nine-month figure only.
Effect if approved: Total 69.11 → 69.86, rank 38 → 34; membership change: no. Scratch copy, single change in isolation.
Status: APPROVED by Dom 2026-11-19 via inbox, applied

## 2026-11-01 — POWL — R3 Balance Sheet Risk 4 → 5  (confidence High)
Event: 10-Q filed 2026-08-04: no revolver borrowings, cash about $634M, nine-month FCF $184.7M. About $350M of customer advances sit in that cash.
Why: Band 5 'Net cash position. Strong FCF generation. No debt concerns.'
Effect if approved: Total 69.11 → 69.86, rank 38 → 34; membership change: no. Scratch copy, single change in isolation.
Status: APPROVED by Dom 2026-11-19 via inbox, applied

_All 2026-11-01 proposals together: MU 88.62→90.37 (rank 1), GOOGL 72.08→70.58 (26→30), SPCX 60.34→59.25 (101→110), POWL 69.11→63.61 (38→82). No membership change and no tier change for MU or GOOGL; no change to any top-20 rank. No change proposed: MU D1, D3, D4, D5, M1, M2, R2, R3, R5; GOOGL D1–D5, M3, R1–R5; SPCX D1–D4, M2, M3, R1–R3, R5; POWL D2, D3, R1, R4, R5. Flagged, not proposed: MU D2 4→5 (ASP +180% and supply allocation are real, but band 4 literally describes a three-supplier market, CXMT is growing, and the rubric warns against rating past pricing); MU R2 (the 2026-09-08 Taiwan strike trigger is literally met, band 1 is not: 11 officials struck 24 hours, no output impact reported); SPCX R1 stays 3 on a new basis (one compute customer at 34.5%; band 2 starts at 40%). POWL reports FQ4 about 2026-11-17 and its 10-K follows, which bears on D1, D4, D5 and R1. Rule-15 rulings are pending for GOOGL and SPCX._

## 2026-11-08 — APP — D3 Moat 2 → 3  (confidence Med)
Event: Q3 10-Q filed 2026-11-04, MD&A: net revenue per installation +55% with installs +2% (first YoY install growth of 2026); revenue $2,184.8M beat the guide and consensus (~$2.07B, stockanalysis.com); Q4 guide $2,365–2,395M vs ~$2.25B consensus (TIKR). The CEO calls the market "more competitive", and the Unity Vector / Edgewater evidence is not rebutted.
Why: Band 2 "Weak moat. Losing share possible. Price-taker behavior" no longer fits a quarter of +55% yield per install. Band 3 "Share roughly stable but pricing is competitive" fits flat-to-up installs in a contested market. Dom's 2026-10-10 D3 call named this print as its revisit point. The case rests on reported fundamentals, not the post-print price bounce. Briefing: per-stock/APP/context-2026-11-08.md.
Effect if approved: Total 70.50 → 71.50, rank 37 → 29; membership change: no (APP also carries a live entry hold to 2026-11-15). Scratch copy, single change in isolation.
Status: APPROVED by Dom 2026-11-19 via inbox, applied

## 2026-11-08 — APP — M1 EPS Revisions 2 → 3  (confidence Low)
Event: Yahoo eps_trend pulled 2026-11-08: FY2026 EPS $15.78 90 days ago → $16.25 now (+3%), current quarter $4.59 → $4.74; FY2027 $20.73 → $20.50 (−1%). Yahoo's revision counts still show more downs than ups over 30 days, which looks stale against the post-print rise in the current figures.
Why: Band 3 "Stable estimates. Neutral revision trend." The 90-day window holds the August–October cuts and the post-print lift, so it nets to roughly flat. Band 4 needs net positive revisions, which the counts do not yet show. Re-check in two weeks.
Effect if approved: Total 70.50 → 71.00, rank 37 → 34; membership change: no. Scratch copy, single change in isolation.
Status: APPROVED by Dom 2026-11-19 via inbox, applied

## 2026-11-08 — DLR — D1 AI Revenue 5 → 4  (confidence Low–Med)
Event: Q3 10-Q (filed 2026-10-30) and Q3 call: DLR still discloses no AI share of revenue. The 2026-05-18 audit row that set D1=5 cites "21% of signings AI-oriented". AI drives new bookings (inference in 15+ markets, Q3 call), but the revenue base is mostly cloud and enterprise colocation.
Why: Band 5 needs ">50% … clearly and reportedly AI-tied"; band 4 is "25-50% … major growth driver". The rubric names "counting data center revenue as AI revenue" as a failure mode. This is a literal band-fit correction, not a new event. Briefing: per-stock/DLR/context-2026-11-08.md.
Effect if approved: Total 57.75 → 56.75, rank 145 → 151; membership change: no. Scratch copy, single change in isolation.
Status: APPROVED by Dom 2026-11-19 via inbox, applied

## 2026-11-08 — DLR — M1 EPS Revisions 2 → 4  (confidence Med)
Event: Core FFO guidance raised three times in 2026: $8.00–8.10 → $8.15–8.20 → $8.30–8.35 (8-K Ex. 99.1, 2026-10-29). Post-print consensus is $8.33, inside the new range (Zacks via Finviz, 2026-10-29). Yahoo next-quarter revisions are 7 up / 2 down over 30 days (pulled 2026-11-08). Yahoo's GAAP-EPS trend is flat, but GAAP EPS is the wrong measure for a REIT.
Why: Band 4 "Net positive revisions. Some up, few down." The 2 rested on net-negative revisions in May. Band 5 (beat-and-raise) is arguable, but dilution (diluted shares +8.7% YoY) and an implied Q4 below Q3 cap it at 4.
Effect if approved: Total 57.75 → 58.75, rank 145 → 134; membership change: no. Scratch copy, single change in isolation.
Status: APPROVED by Dom 2026-11-19 via inbox, applied

## 2026-11-08 — DLR — M2 Relative Strength 4 → 2  (confidence Med)
Event: Yahoo prices, 2026-05-08 → 2026-11-06: DLR −9.6%, XLRE +0.8% (XLRE is the benchmark per the 2026-05-18 precedent). Over 3 months: DLR −8.3%, XLRE −0.1%.
Why: Band 2 "Underperforming sector by 5-20%". DLR trails by about 10 points over 6 months and 8 over 3. No company-specific cause found; heavy ATM issuance (about 8.6M shares at $191.69 average, 10-Q) is the likely overhang.
Effect if approved: Total 57.75 → 56.75, rank 145 → 151; membership change: no. Scratch copy, single change in isolation.
Status: APPROVED by Dom 2026-11-19 via inbox, applied

## 2026-11-08 — KLAC — R3 Balance Sheet Risk 5 → 4  (confidence Med)
Event: 10-Q filed 2026-10-29: $5.95B of senior notes (Note 7) against $4.74B cash and marketable securities at 2026-09-30, so net debt is about $1.2B (about 0.2x EBITDA, estimated). Maturities run 2029–2062; trailing FCF is $4.04B. KLA was also net debt at 2026-06-30.
Why: Band 5 is "Net cash position. Strong FCF generation. No debt concerns"; band 4 is "Modest leverage. ND/EBITDA <2x. Maturities well-spread". This is a literal band-fit correction, not a new event. Holding at 5 is defensible if "no debt concerns" is read as the deciding test. Briefing: per-stock/KLAC/context-2026-11-08.md.
Effect if approved: Total 71.59 → 70.84, rank 28 → 34; membership change: no. Scratch copy, single change in isolation.
Status: APPROVED by Dom 2026-11-19 via inbox, applied

## 2026-11-08 — LITE — M2 Relative Strength 5 → 1  (confidence Med)
Event: Yahoo prices, 2026-05-08 → 2026-11-06: LITE −40.4%, SMH −18.1% (6 months); 3 months: −33.8% vs −18.5%. Causes: the sector selloff from 10-09 (Trefis, 2026-10-19), the all-stock Marvell deal at 4.500 MRVL per LITE (8-K 2026-11-02, LITE −18.6% that day), then MRVL's own slide (TIKR).
Why: Band 1 "Lagging sector by >20%": LITE trails by 22 points over 6 months; over 3 months the 15-point gap would be band 2. The rubric's bias check applies: this is the price read, not a quality read. LITE now trades as a MRVL-linked merger-arbitrage position, so its price inputs mostly reflect MRVL and the odds the deal closes. Briefing: per-stock/LITE/context-2026-11-08.md.
Effect if approved: Total 70.39 → 68.39, rank 38 → 50; tier ✓✓ → ✓ (incidental, not the reason); membership change: no. Scratch copy, single change in isolation.
Status: APPROVED by Dom 2026-11-19 via inbox, applied

## 2026-11-08 — LITE — R1 Customer Concentration 4 → 3  (confidence High)
Event: The FQ1 FY27 10-Q (filed 2026-11-03, segment note) shows the top end customer at 37% of revenue, up from 22% a year earlier; FY2026 10-K: 26.6%. Two 10%+ customers were 48% of the quarter.
Why: Band 3 "Top customer 25-40% of revenue". Both the latest quarter and the full year fall in band 3.
Effect if approved: Total 70.39 → 69.64, rank 38 → 43; membership change: no. Scratch copy, single change in isolation.
Status: APPROVED by Dom 2026-11-19 via inbox, applied

## 2026-11-08 — LITE — R4 Regulatory Risk 4 → 3  (confidence Med)
Event: 10-Q Note 14 (filed 2026-11-03): a BIS/DOJ export-control inquiry opened in August 2024 is still pending. The 2026-06-22 briefing missed it. Antitrust review of the Marvell deal is deal risk, not counted here.
Why: Band 3 "Some pending matters disclosed". This is not a new event; the rating predates the inquiry being found.
Effect if approved: Total 70.39 → 69.64, rank 38 → 43; membership change: no. Scratch copy, single change in isolation.
Status: APPROVED by Dom 2026-11-19 via inbox, applied

_All 2026-11-08 proposals together: APP 70.50→72.00 (rank 37→27), KLAC 71.59→70.84 (28→35), DLR 57.75→56.75 (145→151), LITE 70.39→66.89 (38→65, ✓✓→✓). No membership change; no tier change for APP, KLAC or DLR. No change proposed: APP D1, D2, D4, D5, M2 (6m −16.5% vs IGV +8.5%, still band 1), M3, R1–R5; DLR D2–D5, M3, R1–R5; KLAC D1–D5, M1 (FY EPS +6% over 90d, 20 up / 0 down), M2 (6m −25.7% vs SMH −18.1%, band 2), M3, R1, R2, R4, R5; LITE D1–D5, M1 (FY EPS +33% over 90d, 6 up / 0 down), M3, R2, R3, R5. Flagged, not proposed: KLAC D4 4→5 (factories expanding, $8.87B purchase commitments, but capex only about 4% of revenue); KLAC D5 (the supplier bands read literally give 2; only the semi-equipment anchor holds 4); KLAC R2 (re-check after the Commerce "Affiliates Rule" suspension ends 2026-11-09); LITE R2 (a strict two-leg reading could give 3); LITE rule 15 (FY26 GAAP EPS is dominated by a $7.76B loss on debt extinguishment; trailing EPS stays distorted until about August 2027; the latest quarter's YoY is operational). Rule-35 candidate: LITE (Marvell all-stock deal signed 2026-11-01, a transformative transaction since the last reported quarter); this run may not edit holds._

## 2026-11-09 — VST — no rating change proposed (daily watch)
Re-scored after Q3 (8-K 2026-11-06): Total 72.70 → 71.22, rank 21 → 30, ✓✓ unchanged; not held, no membership change. Briefing: per-stock/VST/context-2026-11-09.md. _Flagged, not proposed:_ the Texas governor-elect's pledge to halt new data centers (2026-11-03 election; secondary sources only) is a pledge, not a proceeding, so it does not fit an R4 band; it bears on D1/D5 and the Texas thesis leg — Dom's call whether to research it. M1 has upward pressure (2026 EBITDA midpoint raised, 2027 initiated at $7.7–8.5B) but VST's M1 is already 4. Rule 15: EPS YoY cell is blank with no ruling in eps-yoy-overrides.json, and Q3 EPS (+85% YoY) includes $559M of unrealized hedge gains — needs a ruling.

## 2026-11-12 — NVDA — R4 Regulatory Risk 3 → 2  (confidence Med)
Event: CEO Jensen Huang resigned 2026-11-11 (8-K Item 5.02, acc 0001045810-26-000082). Around it: a board-commissioned Wachtell Lipton investigation into whether the CEO was targeted by a foreign intelligence operation (Fortune 2026-11-10); House committee chairs requesting testimony, with a Senate subpoena threat, on NVIDIA's export compliance (CNBC live 2026-11-12); US/Singapore probes of Megaspeed, its largest SE-Asian customer; and SDNY's Supermicro diversion probe. These sit on top of the existing DOJ Groq probe (the basis for 3 on 2026-10-06) and the unread Hu v. NVIDIA securities case, 5:26-cv-05496. Source: per-stock/NVDA/context-2026-11-12.md.
Why: Band 2 'Material litigation or active regulatory investigations'. Several active investigations now bear on NVIDIA's own conduct and compliance, not just one deal's structure. Not band 1: no agency action names NVIDIA itself (no BIS penalty or DOJ subpoena to NVIDIA reported). Dom's 2026-05-18 standard (rate enforcement, not scrutiny) is why this is 2 and not 1.
Effect if approved: Total 84.17 → 83.42, rank 3 → 4; membership change: no. Computed on a scratch copy of the workbook (recalc percentile mode), single change in isolation, after today's objective refresh.
Status: APPROVED by Dom 2026-11-12, applied

## 2026-11-12 — NVDA — M2 Relative Strength 1 → 2  (confidence Med)
Event: yfinance adjusted closes, 126 trading days 2026-05-14 → 2026-11-12: NVDA −30.6% vs SMH −13.8% = −16.8pp. Over 63 days: −27.4% vs −15.1% = −12.2pp. The 11-12 bar may be intraday. Replaces the 2026-10-27 entry.
Why: Band 2 'Underperforming sector by 5-20%' on the 6-month window; band 1 needs a lag over 20pp. The margin to band 1 is only ~3pp, so re-check after the 11-17 print before applying.
Effect if approved: Total 84.17 → 84.67, rank 3 → 3; membership change: no. Scratch copy, single change in isolation.
Status: APPROVED by Dom 2026-11-12, applied

## 2026-11-12 — NVDA — M1 EPS Revisions 4 → 5  (confidence Low)
Event: Yahoo eps_trend/eps_revisions, 2026-11-12: +1y EPS $15.93 vs $12.82 90 days ago (+24%), $15.91 30 days ago; 7 up / 0 down in 30 days on +1y. Current quarter 1 down in 7 days. Replaces the 2026-10-27 entry.
Why: On the data, band 5 'Multiple upward revisions ... consensus moving higher' fits the 90-day window. But the data predates this week's analyst target cuts and downgrade (Baird to Neutral; CNBC live 2026-11-12), and estimates will be re-cut after the 11-17 print. **Recommend deciding after the post-print refresh, not now.**
Effect if approved: Total 84.17 → 84.67, rank 3 → 3; membership change: no. Scratch copy, single change in isolation.
Status: SUPERSEDED 2026-11-19 (re-computed below)

_All three 2026-11-12 NVDA proposals together: 84.17 → 84.42, rank 3, ✓✓; no membership change. Holds: D1–D5, M3, R1, R2, R3, R5 (reasons in the briefing §6). Flagged, not proposed: the rubric has no key-person/leadership-transition dimension, so the CEO loss itself moves no rating; that is a rule-8 framework question for Dom._


## 2026-11-14 — META — M2 Relative Strength 5 → 4  (confidence High)
Event: yfinance adjusted closes to 2026-11-13: META +4.6% vs XLC −5.8% over 126 trading days (+10.5pp); +12.9% vs −1.6% over 63 days (+14.5pp). Source: per-stock/META/context-2026-11-14.md.
Why: Band 4 "Outperforming sector by 5-20%". Band 5 needs >20pp over 6 months. Mechanical; window convention as in the 2026-11-08/11-12 entries (6-month primary).
Effect if approved: Total 73.38 → 72.88, tradable rank 17 → 19; membership change: YES — META is held and 19 is past the exit line (18), so a rule-26 exit clock would start, confirming on the next real run if META is still below. Scratch copy of the workbook after the 2026-11-14 weekly-scan refresh (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-11-14, applied (exit clock started 2026-11-14)

## 2026-11-14 — META — R4 Regulatory Risk 2 → 1  (confidence Med)
Event: New Mexico court imposed a $25B civil penalty on 2026-10-21 in the Attorney General's Unfair Practices Act case (jury found 43M+ violations 2026-09-25), with 15% post-judgment interest per press reports; Meta has accrued an undisclosed amount and will appeal (Q3 10-Q, acc. 0001628280-26-066773, Note 10; https://sourcenm.com/2026/10/21/new-mexico-judge-orders-meta-to-pay-state-25b/). Not in the 10-29 briefing or the news-log; the 10-23 briefing's statement that the AG settlement "resolves the largest case" was wrong. Also pending: D.C. AG ($1.7B sought), youth-harm trials, Ofcom Online Safety Act investigation, EU WhatsApp interim measure.
Why: Band 1 "Major regulatory threat (… class action that could be material)". A $25B state judgment is an enforcement outcome, not scrutiny, so it meets Dom's 2026-05-18 "rate enforcement" standard. Counter-case for staying at 2: one state, under appeal, multistate cases settled.
Effect if approved: Total 73.38 → 72.62, tradable rank 17 → 19; membership change: YES (exit clock, as above). Scratch copy of the workbook after the 2026-11-14 weekly-scan refresh (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-11-14, applied (exit clock started 2026-11-14)

## 2026-11-14 — META — M1 EPS Revisions 5 → 3  (confidence Med)
Event: Yahoo eps_trend/eps_revisions, 2026-11-14: next-year (+1y) EPS $33.97 vs $33.95 90 days ago, 22 up / 22 down in 30 days. Current year (0y) $29.12 vs $31.79 (−8.4%), 7 up / 40 down — roughly the size of the Q3 legal charge, so mostly not operating.
Why: Band 3 "Stable estimates" on the next-year line, which earlier entries used as primary (NVDA 2026-11-12). The current-year line alone would read band 2 "Net negative revisions"; band 5 "consensus moving higher" no longer fits either line.
Effect if approved: Total 73.38 → 72.38, tradable rank 17 → 21; membership change: YES (exit clock). Scratch copy of the workbook after the 2026-11-14 weekly-scan refresh (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-11-14, applied (exit clock started 2026-11-14)

_All three META proposals together: 73.38 → 71.12, tradable rank 17 → 27, ✓✓ unchanged; META is held, so approving any one of them starts an exit clock (META sits 0.08 pts above RDDT at tradable rank 18 after the weekly-scan refresh). Holds: D1–D5, M3, R1, R2, R3, R5. Flagged, not proposed: R3 3 is a balance of band 4 debt metrics (~0.2x net debt/EBITDA pro forma) against band 2 cash flow (S&P outlook negative 2026-10-30, FCF forecast negative through 2028, ~$356B uncommenced leases, ~$66B raised in three weeks) — 3→2 becomes arguable if the Q4 call confirms 2027 capex near S&P's >$225B estimate. R1 4 is below its band-text reading (no customer >15% reads 5); original reason unknown. Rule 39: thesis.md section 1 is still accurate, but the rest of thesis.md is stale (header, weights, commitments)._

## 2026-11-14 — ASML — M1 EPS Revisions 4 → 5  (confidence High)
Event: Yahoo eps_trend/eps_revisions, 2026-11-14: next-year EPS €56.43 vs €51.09 90 days ago (+10.5%), current year €41.41 vs €38.05 (+8.8%); 22 up / 0 down (next year) and 20 up / 0 down (current year) in 30 days.
Why: Band 5 "Multiple upward revisions … consensus moving higher". Near-mechanical.
Effect if approved: Total 73.88 → 74.38, tradable rank 16 → 16; membership change: no (held). Scratch copy of the workbook after the 2026-11-14 weekly-scan refresh (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-11-14, applied

## 2026-11-14 — ASML — M2 Relative Strength 2 → 4  (confidence Med)
Event: yfinance closes to 2026-11-13: ASML −0.2% vs SMH −12.5% over 126 days (+12.3pp); −20.5% vs −18.1% over 63 days (−2.4pp).
Why: Band 4 "Outperforming sector by 5-20%" on the 6-month window used as primary in earlier entries. The 3-month window reads band 3; the agent's draft proposed 3 on a blend — 4 is the consistent reading, 3 the conservative one.
Effect if approved: Total 73.88 → 74.88, tradable rank 16 → 15; membership change: no (held). Scratch copy of the workbook after the 2026-11-14 weekly-scan refresh (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-11-14, applied

_Both ASML proposals together: 73.88 → 75.38, tradable rank 16 → 12 (ASML slipped from 15 to 16 in the weekly-scan refresh when STX entered). Holds: D1–D5, M3, R1–R5. Flagged, not proposed: a filed securities class action that no ASML research file recorded — In re ASML Holding N.V. Securities Litigation, S.D.N.Y. 1:24-cv-08664 (filed 2024-11; motion to dismiss mostly denied 2026-03-27; in discovery; status from the plaintiff firm's page, docket not read). It supports R4 at 3 rather than the "3 or 4" left open 2026-05-18. R2 would go to 2 if the MATCH Act (H.R. 8170) is enacted. The daily-watch "guidance lift" headline (11-13) is refuted: no 6-K since 2026-10-14._

## 2026-11-14 — LRCX — M2 Relative Strength 4 → 2  (confidence High)
Event: yfinance closes to 2026-11-13: LRCX −20.5% vs SMH −12.5% over 126 days (−8.0pp); −34.2% vs −18.1% over 63 days (−16.2pp). Drops of −11.8% on 2026-10-22 (in-line December guide) and −16.4% on 2026-11-05 (memory-capex scare).
Why: Band 2 "Underperforming sector by 5-20%" on both windows. Mechanical.
Effect if approved: Total 71.93 → 70.93, tradable rank 23 → 29; membership change: no. Scratch copy of the workbook after the 2026-11-14 weekly-scan refresh (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-11-14, applied

_LRCX holds: D1–D5, M1 (FY27 EPS +17% over 90 days, 19 up / 8 down), M3, R1–R5. Flagged, not proposed: D1 3 could reach 4 only on an AI-revenue estimate (~25%, every input guessed); D4 5 sits above the rubric example for most semi-equipment (4) with capex ~3% of revenue — candidate for the next whole-layer pass. Unconfirmed: the reported Micron Taiwan plant suspension (one secondary source)._

## 2026-11-14 — KLAC — M2 Relative Strength 2 → 3  (confidence Med)
Event: yfinance closes to 2026-11-13: KLAC −15.4% vs SMH −12.5% over 126 days (−2.9pp); −26.0% vs −18.1% over 63 days (−7.9pp). On 2026-11-08 the 6-month gap was −7.6pp (band 2).
Why: Band 3 "In line with sector ±5%" on the 6-month window used as primary on 11-08. The research agent marked M2 "holds, borderline"; this proposal applies the same window convention as the 11-08 entry. Price-driven and could flip back.
Effect if approved: Total 70.35 → 70.85, tradable rank 35 → 31; membership change: no. Scratch copy of the workbook after the 2026-11-14 weekly-scan refresh (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-11-14, applied

_KLAC holds: D1–D5, M1 (now backed by revision data: FY27 +5.9%, 20 up / 0 down), M3 (CEO sale 2026-11-10 under a 10b5-1 plan), R1, R2 (BIS Affiliates Rule suspension extended to 2027-01-10 — re-check then), R4, R5. The 2026-11-08 R3 5→4 proposal stands unchanged and is not repeated._

## 2026-11-14 — VST — D5 Hyperscaler Exposure 5 → 3  (confidence Med on the band fit)
Event: 10-Q Q3 2026 (filed 2026-11-09): Meta PPA delivery partly from late 2026, full by year-end 2027; AWS Comanche Peak delivery from Q4 2027, full by 2032; no new hyperscaler contract since. At full delivery Meta ≈ $1.2–1.6B/yr and AWS ≈ $0.7–0.9B/yr against a $17.7B+ revenue base, i.e. ~5–8% (briefing arithmetic). Source: per-stock/VST/context-2026-11-14.md.
Why: The supplier band 5 needs hyperscalers "combined >30% of revenue"; band 3 is "selling to hyperscalers but not concentrated (5-15% total)", and the rubric's own anchor puts "utilities with DC load" at 2–3. The 2026-05-18 rating of 5 rested on Meta + AWS being anchor customers, without the revenue test. D1 = 2 (5–10%) already reads the same evidence, so D1 2 / D5 5 cannot both stand on the band text.
Effect if approved: Total 70.60 → 68.60, tradable rank 32 → 42, tier ✓✓ → ✓; membership change: no. Scratch copy of the workbook after the 2026-11-14 weekly-scan refresh (recalc percentile mode), single change in isolation.
Status: DEFERRED by Dom 2026-11-14 to a Layer-1 D5 pass (CEG, NEE, TLN carry the same gap)

## 2026-11-14 — VST — M2 Relative Strength 1 → 2  (confidence Med)
Event: yfinance closes to 2026-11-13: VST −4.5% vs XLU +1.8% over 126 days (−6.3pp); −8.8% vs +0.4% over 63 days (−9.2pp).
Why: Band 2 "Underperforming sector by 5-20%"; band 1 needs a lag over 20pp. Sensitive to the post-election rebound.
Effect if approved: Total 70.60 → 71.10, tradable rank 32 → 28; membership change: no. Scratch copy of the workbook after the 2026-11-14 weekly-scan refresh (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-11-14, applied

## 2026-11-14 — VST — M3 Insider Activity 3 → 4  (confidence High)
Event: CEO Burke open-market purchases on 2026-08-24, 08-31 and 09-01 at ~$135, ~$1.17M in total, not under a 10b5-1 plan (Form 4 acc. 0001268406-26-000007 and 0001268406-26-000009). The only insider buy in 12 months; prior briefings missed it.
Why: Rubric decision step 1: exactly one open-market buyer → 4. The single-buyer path to 5 needs "any single open-market buy >$1M"; the largest single trade was ~$0.60M, so 4, not 5 (Dom's call if the total should count).
Effect if approved: Total 70.60 → 71.10, tradable rank 32 → 28; membership change: no. Scratch copy of the workbook after the 2026-11-14 weekly-scan refresh (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-11-14, applied

## 2026-11-14 — VST — R3 Balance Sheet Risk 4 → 3  (confidence Med)
Event: Q3 call (2026-11-06): pro forma net debt / adj. EBITDA 2.8x after Cogentrix; investment grade at two agencies; FCF guided $4.3–5.1B.
Why: Band 3 "ND/EBITDA 2-4x"; band 4 needs <2x. Top of band 3 given the IG ratings and FCF.
Effect if approved: Total 70.60 → 69.85, tradable rank 32 → 36, tier ✓✓ → ✓; membership change: no. Scratch copy of the workbook after the 2026-11-14 weekly-scan refresh (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-11-14, applied

## 2026-11-14 — VST — R1 Customer Concentration 4 → 5  (confidence Low)
Event: no customer disclosed above 10% of revenue; Meta at full delivery ≈ 7% of revenue (briefing arithmetic). Not yet checked against the FY2025 10-K concentration note.
Why: Band 5 "Diversified. No customer >15% of revenue." Low confidence until the 10-K note is read.
Effect if approved: Total 70.60 → 71.35, tradable rank 32 → 26; membership change: no. Scratch copy of the workbook after the 2026-11-14 weekly-scan refresh (recalc percentile mode), single change in isolation.
Status: HELD 2026-11-14 pending a read of the FY2025 10-K customer-concentration note

_All five VST proposals together: 70.60 → 69.60, tradable rank 32 → 38, ✓✓ → ✓; without D5: 70.60 → 71.60, tradable rank 32 → 25, ✓✓. No membership change either way. Holds: D1–D4, M1 (mixed: FY26 −3.7% over 90 days on noisy GAAP, FY27 up), R2, R4, R5. Texas: the governor-elect's moratorium pledge is now wire-verified (AP via Fox26/KSAT); it is a pledge, not a proceeding, so no R4 or hold. Rule 15: the Q3 EPS beat was hedge marks (unrealized hedging revenue $519M vs $162M); ex-marks EPS ≈ $1.97, below consensus — strengthens the open request for a ruling._

## 2026-11-14 — ORCL — M2 Relative Strength 2 → 1  (confidence High)
Event: yfinance closes to 2026-11-13, 126 days: ORCL −34.6% vs IGV +10.3% (−44.8pp) and vs SPY +2.6% (−37pp, the benchmark in the prior audit row).
Why: Band 1 "Lagging sector by >20%" on either benchmark.
Effect if approved: Total 71.42 → 70.92, tradable rank 25 → 29; membership change: no. Scratch copy of the workbook after the 2026-11-14 weekly-scan refresh (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-11-14, applied

## 2026-11-14 — ORCL — M3 Insider Activity 3 → 5  (confidence Med-High)
Event: Director Rusckowski open-market purchase of ~$3.5M at ~$139.35 on 2026-09-29 (Form 4 filed 2026-10-01, https://www.sec.gov/Archives/edgar/data/1341439/000134143926000099/form4.xml). Ellison cancelled his 10b5-1 sale plan 2026-09-12 with no shares sold (8-K 2026-09-14).
Why: Band 5 single-buyer path, "any single open-market buy >$1M discretionary". Mechanical per decision step 1.
Effect if approved: Total 71.42 → 72.42, tradable rank 25 → 22; membership change: no. Scratch copy of the workbook after the 2026-11-14 weekly-scan refresh (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-11-14, applied

## 2026-11-14 — ORCL — R4 Regulatory Risk 4 → 3  (confidence Med)
Event: Securities class action Barrows v. Oracle, 1:26-cv-00127-JLH (D. Del.), filed 2026-02-03, amended 2026-07-14, alleging AI-capex/revenue misstatements; disclosed in the Q1 FY27 10-Q (Note 11); motion-to-dismiss briefing ends 2026-12-18. Missed by the 2026-05-18 rating. Netherlands privacy class action also pending.
Why: Band 3 "Some pending matters disclosed but immaterial". Band 2 if the motion to dismiss is denied or a regulator opens an investigation.
Effect if approved: Total 71.42 → 70.67, tradable rank 25 → 30; membership change: no. Scratch copy of the workbook after the 2026-11-14 weekly-scan refresh (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-11-14, applied

## 2026-11-14 — ORCL — R2 Geographic Risk 4 → 5  (confidence Low-Med)
Event: Q1 FY27 10-Q: revenue 71% Americas, 19% EMEA, 10% APAC; minimal China; no data centers in a risk geography.
Why: Band 5 "No legs … no single geographic or trade-policy shock plausibly impairs >10% of revenue". Named worst shock: an EU sovereignty/trade dispute touching part of the 19% EMEA. The current 4 predates the 2026-06-12 band revision.
Effect if approved: Total 71.42 → 72.17, tradable rank 25 → 23; membership change: no. Scratch copy of the workbook after the 2026-11-14 weekly-scan refresh (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-11-14, applied

## 2026-11-14 — ORCL — R1 Customer Concentration 4 → 3  (confidence Low)
Event: S&P (downgrade to BBB- 2026-07-09) estimates OpenAI at about half of the $638B backlog; Oracle has committed $288B of not-yet-commenced data-center leases (10-Q Q1 FY27 Note 6) against that book. On the briefing's arithmetic OpenAI would be ~27–35% of FY29–30 revenue.
Why: Band 3 "Top customer 25-40%" on the forward book. **On reported revenue the literal reading is 5** (FY26 10-K: no customer ≥10%), so this proposal rests on reading R1 forward-looking — a judgment call for Dom, not a mechanical band fit.
Effect if approved: Total 71.42 → 70.67, tradable rank 25 → 30; membership change: no. Scratch copy of the workbook after the 2026-11-14 weekly-scan refresh (recalc percentile mode), single change in isolation.
Status: DECLINED by Dom 2026-11-14 (keep 4) — reading R1 off the forward backlog is a rubric-definition question, not a rating call; raise it separately

_All five ORCL proposals together: 71.42 → 71.17, tradable rank 25 → 27; without R1: 71.92, tradable rank 24. No membership change. Holds: D1–D5 (D1 on the 3/4 line — re-check at the mid-December print), M1 (FY27 $8.05 → $8.15 over 90 days, stable), R3 2 (S&P BBB-, ~4.5x adjusted leverage, TTM FCF −$28.7B; →1 if cut to junk), R5. Watch: New Mexico force-majeure notice, Wisconsin transmission approval revoked, and the full use of the $20B Investor Day funding cap five days after it was set._

## 2026-11-14 — CRWV — M2 Relative Strength 5 → 1  (confidence High)
Event: yfinance closes to 2026-11-13: CRWV −50.5% vs SMH −12.5% over 126 days (−38.0pp); −49.9% vs −18.1% over 63 days (−31.8pp). Unsecured yields ~15% and record five-year CDS (1,194.5bp) in mid-October.
Why: Band 1 "Lagging sector by >20%". Mechanical.
Effect if approved: Total 64.62 → 62.62, tradable rank 71 → 87; membership change: no. Scratch copy of the workbook after the 2026-11-14 weekly-scan refresh (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-11-14, applied

## 2026-11-14 — CRWV — R1 Customer Concentration 2 → 3  (confidence Med)
Event: Q3 10-Q (acc. 0001769628-26-000465): Customer B 30% and Customer A 24% of Q3 revenue; C and D each <10%; nine months A 33% / B 26%. Customer B holds 33% of receivables. The filing warns letters may not map to the same customers across quarters.
Why: Band 3 "Top customer 25-40%". The 2026-09-22 reason for holding 2 (top three ~72%) no longer holds.
Effect if approved: Total 64.62 → 65.38, tradable rank 71 → 65; membership change: no. Scratch copy of the workbook after the 2026-11-14 weekly-scan refresh (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-11-14, applied

## 2026-11-14 — CRWV — R4 Regulatory Risk 4 → 3  (confidence Med)
Event: Securities class action Masaitis v. CoreWeave, D.N.J. 2:26-cv-00355 (filed 2026-01-12, 10(b)/20(a)), plus four derivative suits (three in D.N.J., consolidated and stayed 2026-05-21; one in D. Del., filed 2026-05-12); loss not estimable (Q2 10-Q litigation note). Missed by the 2026-09-21 briefing; a correction, not a new event.
Why: Band 3 "Some pending matters disclosed but immaterial"; band 2 is arguable.
Effect if approved: Total 64.62 → 63.88, tradable rank 71 → 77; membership change: no. Scratch copy of the workbook after the 2026-11-14 weekly-scan refresh (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-11-14, applied

## 2026-11-14 — CRWV — M3 Insider Activity 2 → 3  (confidence Low — conditional)
Event: October–November insider sales reported as 10b5-1 and tax-withholding, no buys (FourWeekMBA aggregation). EDGAR refused the agent's automated Form 4 requests, so transaction codes and % of holdings are unverified.
Why: Rubric decision step 2: 10b5-1 sales default to 3 at any size. Approve only after the Form 4 codes are confirmed.
Effect if approved: Total 64.62 → 65.12, tradable rank 71 → 67; membership change: no. Scratch copy of the workbook after the 2026-11-14 weekly-scan refresh (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-11-19 via inbox, applied (Form 4 condition checked and met)

_All four CRWV proposals together: 64.62 → 63.12, tradable rank 71 → 82, ✓. No membership change. Holds: D1–D5, M1 (FY27 −4.24 → −3.64 over 90 days, beat-and-raise), R2 (watch: >1.3 GW of contracted power is now outside the US), R3 1, R5. capacity-mw.json candidate (not edited): 4,600 MW contracted as of 2026-09-30 (Q3 release), basis unchanged. No thesis.md exists for CRWV (not a Targets name, so rule 39 does not require one)._

## 2026-11-14 — NBIS — M2 Relative Strength 5 → 1  (confidence High)
Event: yfinance closes to 2026-11-13: NBIS −47.3% vs SMH −12.5% over 126 days (−34.8pp); −56.9% vs −18.1% over 63 days (−38.8pp). Record close $286.69 on 2026-06-18; $115.88 on 2026-11-13; −16% on the Q3 print (2026-11-12).
Why: Band 1 "Lagging sector by >20%". Mechanical.
Effect if approved: Total 64.12 → 62.12, tradable rank 75 → 90; membership change: no. Scratch copy of the workbook after the 2026-11-14 weekly-scan refresh (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-11-14, applied

## 2026-11-14 — NBIS — R3 Balance Sheet Risk 3 → 2  (confidence Med)
Event: Q3 6-Ks (acc. 0001104659-26-126008 / -126238): debt $14.19B at 9/30 (from ~$8.4B at 3/31) plus a $3.5B Citi bridge due 2027-10-16; cash $7.43B; Q3 operating cash flow −$273M; TTM FCF ≈ −$12.4B; shares outstanding +15.4% in two quarters (converts, ATM, prefunded warrants).
Why: Band 2 "FCF marginal. Maturity wall in next 2 years" — FCF is deeply negative and the bridge matures inside two years. Net debt / annualized Q3 adj. EBITDA ≈ 3.6x, but ≈ 12x excluding the $325M non-recurring partnership revenue. Not band 1: $7.4B cash, prepayment model, $38.7B RPO.
Effect if approved: Total 64.12 → 63.38, tradable rank 75 → 80; membership change: no. Scratch copy of the workbook after the 2026-11-14 weekly-scan refresh (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-11-14, applied

_Both NBIS proposals together: 64.12 → 61.38, tradable rank 75 → 98, ✓. No membership change. Holds: D1–D5, M1, M3, R1 3 (flagged: the $38.7B backlog is probably concentrated in Microsoft and Meta, no breakdown disclosed — would argue 2), R2, R4, R5. Rule-35: guidance cut on 2026-11-12 (FY26 revenue to $3.0–3.2B from $3.0–3.4B; ARR target pushed to Feb 2027 and ARR guidance withdrawn) — entry hold added. capacity-mw.json candidate (not edited): ≥4,000 MW contracted power (Q3 letter, same definition as Q2)._

## 2026-11-15 — TSM — M2 Relative Strength 2 → 4  (confidence High)
Event: yfinance adjusted closes to 2026-11-13: TSM −0.9% vs SMH −12.5% over 126 trading days (+11.6pp); −7.2% vs −18.1% over 63 days (+10.8pp); vs SOXX +10.9pp / +12.6pp (per-stock/TSM/context-2026-11-15.md).
Why: Band 4 "Outperforming sector by 5-20%" on every window. Mechanical.
Effect if approved: Total 82.58 → 83.58, tradable rank 5 → 3; membership change: no. Scratch copy of the workbook as of 2026-11-15 (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-11-19 via inbox, applied

## 2026-11-15 — TSM — R1 Customer Concentration 3 → 4  (confidence Med)
Event: Largest customer ~19% of FY2025 revenue (NVIDIA; Apple ~17%), FY2025 annual report as reported by TrendForce 2026-03-02 and MacRumors. The May rating of 3 rested on Apple's share of wafer allocation, not revenue share — a correction of basis, not a new event. 20-F customer note not read directly.
Why: Band 4 "Top customer 15-25%".
Effect if approved: Total 82.58 → 83.33, tradable rank 5 → 5; membership change: no. Scratch copy as above, single change in isolation.
Status: APPROVED by Dom 2026-11-19 via inbox, applied

_Both TSM proposals together: 82.58 → 84.33, tradable rank 5 → 3, tier unchanged (✓✓). Holds: D1–D5 (D1 5 inferred — HPC 68% of Q3 includes some non-AI), M1 5 (FY26 EPS +4.8%, FY27 +9.9% over 90 days), M3 5 (three insider buys in 12 months incl. director Splinter 2026-11-05, yfinance, Form 4 not checked), R2 2 (rubric anchor), R3 5 (net cash), R4 4, R5 5. FY26 growth guide raised to ~44% USD on the Q3 call; October revenue NT$586.89B, +59.7% YoY (6-K 2026-11-10)._

## 2026-11-15 — ONTO — D4 Capacity/Execution 5 → 4  (confidence Med)
Event: TTM capex ~$14M (yfinance cash flow, four quarters $1.6M/$3.7M/$3.6M/$5.1M); output growing via an "extended factory model" and a $424M inventory build, no funded multi-year capex program (Q3 10-Q, acc. 0001193125-26-453859). The original 5 was justified by demand (growth/backlog), not capacity.
Why: Band 4 "Active expansion in progress. Capacity growing meaningfully YoY"; band 5 requires "Major buildout funded… Multi-year capex program".
Effect if approved: Total 71.29 → 70.29, tradable rank 24 → 35; membership change: no. Scratch copy of the workbook as of 2026-11-15 (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-11-19 via inbox, applied

## 2026-11-15 — ONTO — R3 Balance Sheet Risk 5 → 4  (confidence Med)
Event: The 0% 2031 convert plus the ~$720M Rigaku stake purchase (closed 2026-08-10, 8-K) moved ONTO from net cash to small net debt: cash + securities $1.25B vs ~$1.47B debt (Q3 10-Q); ND/EBITDA ~0.56. Counterpoint: the listed Rigaku stake ($679M at 9/30) makes it net cash on an economic basis.
Why: Band 4 "Modest leverage. ND/EBITDA <2x. Maturities well-spread"; band 5 requires "Net cash position".
Effect if approved: Total 71.29 → 70.54, tradable rank 24 → 33; membership change: no. Scratch copy as above, single change in isolation.
Status: APPROVED by Dom 2026-11-19 via inbox, applied

_Both ONTO proposals together: 71.29 → 69.54, tradable rank 24 → 38, tier ✓✓ → ✓ — disclosed, not a reason for or against either proposal. Holds: D1 5 (AI share >50% is an estimate), D2 4, D3 4, D5 4, M1 5 (beat-and-raise; 2027 EPS $11.70 → $12.86), M2 2 (126d −12.6pp vs SMH; 63d −23.9pp would read 1 — re-check next pass), M3 3, R1 4 (top customer 16.8% of 9M revenue), R2 4 (42.7% of Q3 shipped to Taiwan), R4 4, R5 5. Q3 revenue $409.7M, +87.8% YoY; FY26 growth guide >45%. Rule-15 note (no ruling written): GAAP EPS YoY includes a $40.8M unrealized Rigaku loss — future quarters will swing with Rigaku's share price._

## 2026-11-15 — INTU — no change
All 13 ratings hold (per-stock/INTU/context-2026-11-15.md): D1 2, D2 3, D3 2, D4 3, D5 3, M1 2 (clean 60-day FY27 EPS $24.18 → $23.80; 19 cuts / 2 raises on next quarter), M2 1 (126d INTU −12.3% vs IGV +10.3%, −22.5pp), M3 4, R1 5, R2 5, R3 4, R4 2, R5 1 (Credit Karma Tax free federal filing relaunched 2026-10-20 — a further self-inflicted price cut). Entry hold (expires 2026-11-21): event unresolved (Baldwin/Bruce related in N.D. Cal., no lead-plaintiff order found), but Bruce passes 90 days today, so neither case meets the rule-35 "last 90 days" test after today; review event (Q1 FY27, confirmed 2026-11-19 by Intuit release 2026-10-29) lands before expiry. Renewal is Dom's call.

## 2026-11-15 — GMED — M1 EPS Revisions 5 → 2  (confidence High)
Event: After the 2026-11-05 revenue guidance cut (FY26 $3.18–3.22B → ~$3.09B; Ex-99.1, acc. 0001628280-26-071042), yfinance 30-day revisions were 8 down / 1 up on both FY26 and FY27; consensus FY26 $5.00 → $4.98, FY27 $5.40 → $5.34 (per-stock/GMED/context-2026-11-15.md).
Why: Band 2 "Net negative revisions, some cuts" — the cuts are small, so not band 1.
Effect if approved: Total 71.24 → 69.74, tradable rank 25 → 36, tier ✓✓ → ✓ (disclosed, not the reason); membership change: no. Scratch copy of the workbook as of 2026-11-15 (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-11-19 via inbox, applied

## 2026-11-15 — GMED — M2 Relative Strength 2 → 1  (confidence Med-High)
Event: yfinance closes to 2026-11-13 vs IHI (benchmark used in prior GMED briefings): 63 days GMED −16.0% vs IHI +4.2% (−20.2pp); 126 days −5.9% vs +20.1% (−26.0pp). Larger gaps vs XLV. Stock −18.4% over 11-05/11-06 on the print.
Why: Band 1 "Lagging sector by >20%" (the 3-month gap is just over the line; the 6-month is clear).
Effect if approved: Total 71.24 → 70.74, tradable rank 25 → 32; membership change: no. Scratch copy as above, single change in isolation.
Status: APPROVED by Dom 2026-11-19 via inbox, applied

_Both GMED proposals together: 71.24 → 69.24, tradable rank 25 → 40, ✓. Holds: D1 2 (most debatable — 9M robotics 3.8% of sales is band 1 by the letter; Q3 robotics $34.9M, +24.3%, 4.6% of sales, 10-Q Note 4), D2 2, D3 3 (watch: US spine +~2%), D4 4, D5 2, M3 3 (yfinance only, Form 4 not pulled), R1 5, R2 5, R3 5, R4 3 (FDA 2024 robot warning-letter closure from a secondary source only), R5 5. EPS YoY clean this quarter (GAAP $1.04 vs $0.88) — the existing June-quarter rule-15 entry will show STALE; needs a fresh ruling (none written). **Rule-35 candidate (not added — this job may not edit holds):** revenue guidance cut 2026-11-05; suggested expiry just after the Q4 report (~late Feb 2027). GMED is not held. Thesis break trigger half met: organic growth slowed to market rate, but robotics share did not stall._

## 2026-11-16 — MU — R4 Regulatory/Litigation Risk 3 → 2  (confidence Med; update to the 2026-11-01 proposal, not a second change)
Event: 2026-11-14, Judge Noël Wise (N.D. Cal.) denied the joint motion to dismiss the DRAM supply-conspiracy class action, *Garciaguirre v. Samsung Electronics*, No. 5:26-cv-06345; the case enters discovery (TechPowerUp, Wccftech, 2026-11-16).
Why: Strengthens the band-2 reading ("Material litigation") in the 2026-11-01 proposal: the case survived the pleading stage and has a docket number. Still not band 1: private civil complaint, no liability finding, no government probe found.
Effect if approved: Total 88.32 → 87.57, rank 1 → 1 (tradable); membership change: no. Scratch copy, single change in isolation, 2026-11-16 workbook.
Status: APPROVED by Dom 2026-11-19 via inbox, applied

## 2026-11-19 — NVDA — M1 EPS Revisions 4 → 5  (confidence Med-High; re-computed post-print, replaces the 2026-11-12 entry)
Event: Yahoo eps_trend/eps_revisions, 2026-11-19 (two days after the Q3 FY27 print, 8-K acc 0001045810-26-000088): next-year (+1y, FY28) EPS $16.61 vs $15.91 7 days ago (+4.4%) and $12.99 90 days ago (+27.7%); 7 up / 0 down in 30 days, 3 up in 7 days. Current year (0y, FY27) $9.64 vs $9.00 90 days ago (+7.1%), 2 up / 0 down. Next quarter $3.33 vs $2.88 90 days ago. Current quarter: 1 down in 30 days (the only cut). Company raised its FY28 growth outlook to ~75% from 70% (call transcript) after a beat-and-raise quarter (revenue +6.2% and EPS +8.1% vs consensus; Q4 guide +3.9% vs consensus). Source: per-stock/NVDA/context-2026-11-19.md.
Why: Band 5 "Multiple upward revisions. Beat-and-raise pattern. Consensus moving higher." Every annual and next-quarter line is moving up, on the next-year line used as primary in earlier entries. The 11-12 objection (data predated analyst target cuts) is answered: the cuts were to price targets, not EPS, and post-print estimates rose. Residual caveat: the post-print revision wave may still be incomplete, but it can only add to band 5 unless cuts appear.
Effect if approved: Total 83.85 → 84.35, tradable rank 3 → 3, ✓✓ unchanged; membership change: no. Scratch copy of the 2026-11-19 workbook (after the 2026-11-18 re-score), recalc percentile mode, single change in isolation.
Status: APPROVED by Dom 2026-11-19 via inbox, applied

## 2026-11-19 — NVDA — R4 Regulatory Risk: holds at 2, flagged (no change proposed)
Event: Since the 11-12 approval (3 → 2): (a) WSJ reported 2026-11-17 that the SEC opened a civil probe into whether NVIDIA's disclosures misled investors — unconfirmed by the SEC or NVIDIA, no subpoena reported (TechCrunch/Bloomberg citing WSJ); (b) a proposed securities class action, *Kistenmacher v. NVIDIA Corp. and Jen-Hsun Huang* (N.D. Cal., class period 2025-10-09 → 2026-11-08), and a derivative suit, *Vanegas v. Huang et al.*, both filed ~week of 2026-11-09, case numbers not found; (c) House Energy & Commerce asked interim CEO Kress for an export-compliance briefing before 2026-12-02, and the general counsel agreed to a closed-door transcribed interview that day (The Hill). Source: per-stock/NVDA/context-2026-11-19.md §3.
Why no change: Band 1 ("Major regulatory threat (e.g., DOJ antitrust ... class action that could be material)") is arguable on the rubric's text. Held at 2 because Dom's 2026-05-18 standard rates enforcement, not scrutiny: the SEC probe is a press report, the suits are fresh allegations of the kind filed after any sharp drawdown, and the META 2 → 1 precedent (2026-11-14) rested on a $25B court judgment. **Would become a proposal for 1 on:** NVIDIA confirming an SEC inquiry (e.g., in the coming 10-Q), a Wells notice or subpoena, any BIS/DOJ action naming NVIDIA, or a court sustaining the class action.
Effect if Dom moved it anyway: Total 83.85 → 83.10, tradable rank 3 → 4, ✓✓ unchanged; membership change: no. Same scratch copy, single change in isolation.
Status: FLAGGED — Dom's call

_Both NVDA items together (M1 → 5 and R4 → 1): 83.85 → 83.60, rank 3, no membership change. Holds (reasons in context-2026-11-19.md §6): D1–D5 5, M2 2 (−13.7pp vs SMH over 126 days to the 11-18 close; −12.0pp over 63 days — band 2; the after-hours gain reversed), M3 3 (no Form 4 since 11-12), R1 4, R2 2, R3 5 (watch: AR +28% and inventory +26% q/q vs revenue +20%; DSO 64; TTM FCF conversion 66%), R5 5. Litigation docket script skipped (privacy guard); capitulation flag fires again (P/S 0.3rd pctile), forecast from 10-27 still open._

## 2026-11-19 — NVDA — R4 Regulatory Risk 2 → 1  (confidence Med; daily watch, supersedes the same-day "holds at 2, flagged" entry)
Event: California AG Rob Bonta served NVIDIA an investigative subpoena, reported 2026-11-19 ([CNBC](https://www.cnbc.com/2026/11/19/nvidia-california-bonta-subpoena-china-chips.html), [Bloomberg](https://www.bloomberg.com/news/articles/2026-11-19/california-probing-if-nvidia-misled-investors-over-china-risks)): whether NVIDIA's or the former CEO's actions let China obtain advanced chips or confidential information, whether it broke the state's corporate-security law, and whether it misled investors. Adds to the reported SEC civil probe, the *Kistenmacher* securities class action, the *Vanegas* derivative suit and the 12-02 House interview (same-day entry above). Source: per-stock/NVDA/context-2026-11-19.md (addendum).
Why: The morning entry named "a Wells notice or subpoena" as the trigger for a band-1 proposal; a state AG investigative subpoena is the first government compulsory process in this situation, and it covers both export diversion and investor disclosure. Band 1 "Major regulatory threat" now fits on enforcement, not just scrutiny. Against: it is a state, not federal, investigation; no charges; the META 2 → 1 precedent rested on a court judgment. Hence Medium, not High.
Effect if approved: Total 83.85 → 83.10, tradable rank 3 → 4, ✓✓ unchanged; membership change: no. Scratch copy of the 2026-11-19 workbook, recalc percentile mode, single change in isolation. With M1 → 5 also approved: 83.60, rank 3.
Status: APPROVED by Dom 2026-11-19 via inbox, applied

## 2026-11-19 — Inbox review passes (Dom-approved in session, applied)

_Two passes Dom approved running on 2026-11-19, results approved in the same session and applied directly: the Layer-1 D5 absolute-lens pass (closes the 2026-11-14 VST D5 deferral) and the R1 forward-backlog re-check. Each change has a Rating Audit row with the full rationale. Holds (current rating fits): TLN, NRG, D, AEP, DUK, SO, XEL, CCJ, UEC, BWXT, BE, EQT, RRC, AR, EXE, CMI, NXT, TE, PSIX (D5); MSFT, GOOGL, AVGO, SNDK, MU, CRWV, NBIS, IREN, WULF, CLSK, SPCX, TLN, APLD, CORZ, BTDR, HIVE, LEU (R1). Flagged, not changed: BE R1 (reported revenue reads band 2), LEU R1 and AEVA R1 (reported revenue reads band 3), APLD R1 possibly over-penalized; rubric gap for direct hyperscaler sales under 5%; whether AI labs/neoclouds count as hyperscalers (decided SEI, partly BE)._

- VST D5 5 → 3 (Med). Status: APPROVED by Dom 2026-11-19, applied
- CEG D5 5 → 3 (Med). Status: APPROVED by Dom 2026-11-19, applied
- NEE D5 5 → 3 (Low). Status: APPROVED by Dom 2026-11-19, applied
- ETR D5 3 → 4 (Low). Status: APPROVED by Dom 2026-11-19, applied
- PPL D5 3 → 2 (Med-Low). Status: APPROVED by Dom 2026-11-19, applied
- LEU D5 3 → 2 (Med). Status: APPROVED by Dom 2026-11-19, applied
- SMR D5 2 → 1 (Med). Status: APPROVED by Dom 2026-11-19, applied
- OKLO D5 3 → 2 (Low). Status: APPROVED by Dom 2026-11-19, applied
- NNE D5 2 → 1 (Med). Status: APPROVED by Dom 2026-11-19, applied
- GNRC D5 3 → 4 (Med-High). Status: APPROVED by Dom 2026-11-19, applied
- SEI D5 4 → 3 (Low). Status: APPROVED by Dom 2026-11-19, applied
- PUMP D5 3 → 2 (Med). Status: APPROVED by Dom 2026-11-19, applied
- BW D5 3 → 2 (Med-High). Status: APPROVED by Dom 2026-11-19, applied
- PLUG D5 2 → 1 (Med). Status: APPROVED by Dom 2026-11-19, applied
- ORCL R1 4 → 3 (Med-Low). Status: APPROVED by Dom 2026-11-19, applied
- RIOT R1 3 → 1 (Med-High). Status: APPROVED by Dom 2026-11-19, applied
- HUT R1 3 → 1 (Med). Status: APPROVED by Dom 2026-11-19, applied
- CIFR R1 3 → 2 (Low-Med). Status: APPROVED by Dom 2026-11-19, applied

## 2026-11-30 — NVDA — M2 Relative Strength 3 → 2  (confidence Low)
Event: yfinance adjusted closes, 126 trading days 2026-06-01 → 2026-11-30: NVDA −31.9% vs SMH −26.1% = −5.8pp; 63 days: −30.8% vs −19.3% = −11.5pp. Source: per-stock/NVDA/context-2026-11-30.md.
Why: Band 2 "Underperforming sector by 5-20%" fits on both the 6-month and the 3-month window. Against: the 6-month reading is 0.8pp inside the band edge and moves by several points in a session (126-day gap: +1.6pp 11-24, −0.6pp 11-25, −2.0pp 11-27), and Dom set 3 on 2026-11-25 from the 11-24 close. Waiting for a few more closes is reasonable. Low for that reason.
Effect if approved: Total 83.81 → 83.31, tradable rank 4 → 5, ✓✓ unchanged; membership change: no. Scratch copy of the current workbook, recalc percentile mode, single change in isolation.
Status: DECLINED by Dom 2026-12-02 via inbox — re-measured 2026-12-02: 126-day gap vs SMH narrowed to −0.5pp (band 3); only the 63-day window (−14.9pp) reads band 2. Keep 3.

## 2026-11-30 — MSFT — R4 Regulatory/Litigation Risk 3 → 2  (confidence Med)
Event: Reuters 2026-11-30 (via WKZO, two unnamed sources): the European Commission is set to designate Azure a Digital Markets Act gatekeeper, final decision in the coming weeks; preliminary position issued 2026-06-25 (Commission). FTC cloud/AI probe reported ongoing with demands to at least six rivals (Bloomberg Law, Feb 2026, via search summary). Briefing: per-stock/MSFT/context-2026-11-30.md.
Why: Band 2 'Material litigation or active regulatory investigations'. The 3 rests on a 2026-05-18 row that predates the June position. Against: not final, anonymous sourcing, no fine or finding of wrongdoing, and the FQ1 FY27 10-Q (Note 13) calls nothing material and does not mention either matter. Could wait for the Commission's decision. Litigation script skipped (privacy guard).
Effect if approved: Total 80.42 → 79.67, rank 7 → 8; membership change: no. Computed on a scratch copy of the workbook (recalc percentile mode), single change in isolation.
Status: DECLINED by Dom 2026-12-02 via inbox — wait for the Commission's final DMA gatekeeper decision; re-propose when it lands.

## 2026-12-06 — KLIC — D1 AI Revenue % 4 → 3  (confidence Med)
Event: FY2026 10-K (filed 2026-11-19), MD&A segment table: Advanced Solutions (TCB, die-attach — the direct AI line) $112.7M of $1,183M revenue = 9.5%, with an operating loss of $(38.4)M. The ball-bonder rise the 10-K credits to "AI adoption and global data center buildouts" is mainly China packaging capacity. Source: per-stock/KLIC/context-2026-12-06.md.
Why: Band 3 "10-25%. Meaningful AI exposure but legacy/non-AI is still majority." The direct AI line is under 10%; even with part of general-semi counted as AI demand, AI-driven revenue does not reach band 4's 25-50%.
Effect if approved: Total 72.11 → 71.11, rank 24 → 28 (tradable 23 → 26); membership change: no. Computed on a scratch copy of the workbook (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-12-14 via inbox, applied

## 2026-12-06 — KLIC — D4 Capacity Investment 5 → 4  (confidence Low)
Event: FY2026 10-K Liquidity: FY27 capex guided at $30-34M; Item 1 Backlog: $720M backlog, mostly cancellable "with limited or no penalties." Singapore Advanced Solutions capacity raised to ~$500M a year (Q4 call recap, Finviz).
Why: Band 4 "Active expansion in progress. Capacity growing meaningfully YoY" (the rubric anchors most semi-equipment in this cycle at 4). Band 5 needs "Major buildout funded... customer commitments backing it", and the capex and cancellable backlog do not meet that.
Effect if approved: Total 72.11 → 71.11, rank 24 → 28 (tradable 23 → 26); membership change: no. Scratch copy, single change in isolation.
Status: APPROVED by Dom 2026-12-14 via inbox, applied

## 2026-12-06 — KLIC — D5 Hyperscaler Exposure 4 → 3  (confidence Med)
Event: FY2026 10-K Note 16: the largest customers are Chinese OSATs (Haoseng 16.1%, Huatian 13.5%); first panel-level TCB tools went to two Taiwan packaging houses (press release 2026-11-18). No hyperscaler revenue or program is disclosed.
Why: Band 3 sits at the rubric's semi-equipment anchor (3-4). Band 4 needs a demonstrated hyperscaler anchor, which is absent; the subagent read the facts as band 2 ("Indirect exposure — selling to mid-tier customers who sell to hyperscalers"). I propose 3, not 2, because the rubric anchors semi-equipment at 3-4.
Effect if approved: Total 72.11 → 71.11, rank 24 → 28 (tradable 23 → 26); membership change: no. Scratch copy, single change in isolation.
Status: APPROVED by Dom 2026-12-14 via inbox, applied

## 2026-12-06 — KLIC — M1 EPS Revisions 3 → 4  (confidence Med)
Event: Guided quarterly non-GAAP EPS stepped up every call: $0.33 → $0.67 → $1.00 → $1.42 → $1.65. Q4 FY26 beat (revenue $410.3M vs $375M consensus; EPS $1.52 vs $1.44) and the Q1 guide was above estimates (Finviz/Earnings Whispers, 2026-11-18/19). Chartmill (2026-11-14, search snippet only): next-year EPS revisions +25.4% over 3 months.
Why: Band 4 "Net positive revisions." The evidence could support band 5 ("Multiple upward revisions. Beat-and-raise pattern"), but no post-print revision table was verified, so I propose 4.
Effect if approved: Total 72.11 → 72.61, rank 24 → 24 (tradable 23 → 23); membership change: no. Scratch copy, single change in isolation.
Status: APPROVED by Dom 2026-12-14 via inbox, applied

## 2026-12-06 — KLIC — M2 Relative Strength 5 → 2  (confidence Med)
Event: Yahoo adjusted closes to 2026-12-04: 126 trading days, KLIC −38.2% vs SMH −22.6% = −15.6pp; 63 trading days, −25.8% vs −22.3% = −3.6pp.
Why: Band 2 "Underperforming sector by 5-20%" on the 6-month basis used by earlier audits; the 3-month window reads band 3. Neither window supports 5 ("Outperforming sector by >20%"). Confidence is Med because the two windows disagree (2 vs 3).
Effect if approved: Total 72.11 → 70.61, rank 24 → 29 (tradable 23 → 27); membership change: no. Scratch copy, single change in isolation.
Status: APPROVED by Dom 2026-12-14 via inbox, applied

## 2026-12-06 — KLIC — R2 Geographic Risk 4 → 3  (confidence Med)
Event: FY2026 10-K Note 15 and MD&A: China destination sales $795.4M = 67.2% of revenue (55.6% the year before); China-headquartered customers 56.3%. Item 1A cites BIS export controls, including high-bandwidth memory, and falling selling prices in China.
Why: Band 3 "Two legs. Shipment concentration PLUS China/trade-policy overhang (current or plausible restrictions)." Worst plausible shock: US–China export or tariff escalation affecting ~56-67% of revenue. Band 4 requires no material China/policy overhang. KLIC was already on the R2 review list (rubric-calibration-notes.md).
Effect if approved: Total 72.11 → 71.36, rank 24 → 25 (tradable 23 → 24); membership change: no. Scratch copy, single change in isolation.
All six KLIC proposals together: Total 72.11 → 67.36, rank 24 → 54 (tradable 23 → 50); membership change: no (not held).
Status: APPROVED by Dom 2026-12-14 via inbox, applied

## 2026-12-06 — TER — R2 Geographic Risk 4 → 3  (confidence Med)
Event: Q3 2026 10-Q (acc. 0001193125-26-441091) MD&A revenue by customer site: Korea 32%, China 21%, Taiwan 14% (China 11% in Q1, 15% for nine months). The 10-Q says trade compliance "has limited our ability to compete in certain regions." The MATCH Act (tool servicing restrictions) is pending; its passage is not confirmed.
Why: Band 3 "Two legs. Shipment concentration PLUS China/trade-policy overhang (current or plausible restrictions)." Worst plausible shock: a China tool-and-service ban hitting ~21% of quarterly revenue. The anchor that put TER at 4 ("limited China overhang") was written when China was 11%. Source: per-stock/TER/context-2026-12-06.md.
Effect if approved: Total 72.89 → 72.14, rank 23 → 23 (tradable 22 → 22); membership change: no. Scratch copy, single change in isolation.
Status: APPROVED by Dom 2026-12-14 via inbox, applied

## 2026-12-06 — WDC — M2 Relative Strength 1 → 2  (confidence High)
Event: Yahoo adjusted closes to 2026-12-04: 126 trading days, WDC −38.3% vs SMH −22.6% = −15.6pp; 63 trading days, −32.4% vs −22.3% = −10.2pp.
Why: Band 2 "Underperforming sector by 5-20%" on both windows. Band 1 needs lagging by >20%. The semis benchmark itself fell sharply, so the stock's ~65% fall from its June peak is mostly sector-wide (11-05 election-day chip selloff; per-stock/WDC/context-2026-12-06.md).
Effect if approved: Total 74.44 → 74.94, rank 16 → 16 (tradable 15 → 15); membership change: no. Scratch copy, single change in isolation.
Status: APPROVED by Dom 2026-12-14 via inbox, applied

## 2026-12-06 — WDC — R1 Customer Concentration 3 → 4  (confidence Med)
Event: FQ1 FY27 10-Q (acc. 0001628280-26-066933) now counts sales to the end customer rather than the distributor: top customer 14%, second 13%, top 10 = 64%. The same quarter last year, restated: top customer 16%, top 10 = 73%.
Why: Band 4 "Top customer 15-25%. Manageable concentration." The 3 rested on 71-73% top-10 concentration under the old count; band 3 needs a top customer at 25-40%, which no figure supports. This quarter alone (14%) would read band 5 ("No customer >15%"); I propose 4 because the restated prior year is 16% and the top two together are 27%.
Effect if approved: Total 74.44 → 75.19, rank 16 → 16 (tradable 15 → 15); membership change: no. Scratch copy, single change in isolation.
Both WDC proposals together: Total 74.44 → 75.69, rank 16 → 14 (tradable 15 → 14); membership change: no (already held).
Status: APPROVED by Dom 2026-12-14 via inbox, applied

## 2026-12-13 — MU — M2 Relative Strength 3 → 4  (confidence Med)
Event: Yahoo adjusted closes to 2026-12-11: 126 trading days, MU −22.9% vs SMH −31.1% = +8.2pp; 63 days, −18.1% vs −21.1% = +3.0pp.
Why: Band 4 "Outperforming sector by 5-20%" on the 6-month window used in the 2026-11-25 refresh. The 3-month window reads band 3, hence Med. MU reports 2026-12-17, so this may move within days.
Effect if approved: Total 88.64 → 89.14, rank 1 → 1 (tradable 1 → 1); membership change: no. Computed on a scratch copy of the workbook (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-12-14 via inbox, applied

## 2026-12-13 — PLTR — M2 Relative Strength 4 → 5  (confidence High)
Event: Yahoo adjusted closes to 2026-12-11: 126 trading days, PLTR +40.5% vs IGV +7.1% = +33.4pp; 63 days, +12.7pp.
Why: Band 5 "Outperforming sector by >20% over 6 months." It was +19.1pp on 2026-11-24, just under the line.
Effect if approved: Total 76.84 → 77.34, rank 11 → 10 (tradable 11 → 10); membership change: no. Computed on a scratch copy of the workbook (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-12-14 via inbox, applied

## 2026-12-13 — VRT — R4 Regulatory/Litigation Risk 5 → 3  (confidence Med)
Event: In re Vertiv Holdings Co Securities Litigation, 22-cv-3572 (S.D.N.Y., filed 2022-05-03), a putative class action under 10(b)/20(a), is described as pending in the Q2 2026 10-Q (acc. 0001628280-26-050609, read in the cached filing), with a stayed derivative suit. These are allegations, not findings. Briefing: per-stock/VRT/context-2026-12-13.md.
Why: Band 3 "Some pending matters disclosed but immaterial." Band 5 ("Clean. No material overhangs") does not fit a filing that singles the case out. Against: the case is four years old and partly dismissed, so 4 is arguable. Status is confirmed only as of the Q2 10-Q; the Q3 legal note could not be read.
Effect if approved: Total 76.97 → 75.47, rank 10 → 13 (tradable 10 → 12); membership change: no. Computed on a scratch copy of the workbook (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-12-14 via inbox, applied

## 2026-12-13 — APH — D1 AI Revenue % 3 → 4  (confidence Med)
Event: IT datacom was 48% of Q3 2026 sales (Zacks call summary, search snippet only) and about three-quarters of it is AI-related (StockStory Q3 deep dive, page read), which gives ~36% of sales (computed). Briefing: per-stock/APH/context-2026-12-13.md.
Why: Band 4 "25-50%. Strong AI exposure that's a major growth driver." The 48% has not been confirmed on a filing or transcript; confirm it before applying.
Effect if approved: Total 73.75 → 74.75, rank 18 → 16 (tradable 16 → 15); membership change: YES on its own (APH would reach rank 15, with WDC at 16 inside the hold band). Computed on a scratch copy of the workbook (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-12-14 via inbox, applied

## 2026-12-13 — APH — M1 EPS Revisions 4 → 5  (confidence High)
Event: Yahoo, 2026-12-13: FY2027 EPS consensus $3.24 → $3.66 over 90 days (+13%); 17 estimates up and 0 down in 30 days. Q3 beat with the Q4 guide above estimates (2026-10-28 8-K).
Why: Band 5 "Multiple upward revisions. Beat-and-raise pattern. Consensus moving higher."
Effect if approved: Total 73.75 → 74.25, rank 18 → 17 (tradable 16 → 16); membership change: no. Computed on a scratch copy of the workbook (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-12-14 via inbox, applied

## 2026-12-13 — APH — M3 Insider Activity 3 → 5  (confidence Med)
Event: Director Robert Livingston bought 10,000 shares at $128.51 (~$1.29M, pre-split) on 2026-02-05: Form 4 code P, 10b5-1 box unchecked (acc. 0001104659-26-011488, read in the cached filing).
Why: Band 5 "any single open-market buy >$1M discretionary." Against: executives sold heavily over the same 12 months, some in late November and December with no 10b5-1 plan reported (StockTitan), and the purchase leaves the 12-month window on 2027-02-05.
Effect if approved: Total 73.75 → 74.75, rank 18 → 16 (tradable 16 → 15); membership change: YES on its own (APH would reach rank 15, with WDC at 16 inside the hold band). Computed on a scratch copy of the workbook (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-12-14 via inbox, applied

## 2026-12-13 — APH — R2 Geographic Risk 4 → 2  (confidence Med)
Event: FY2025 10-K: China is ~16% of net sales and ~37% of long-lived assets, up from 29% a year earlier. The current 4 rests on one word, "Global." (2026-05-18 audit row).
Why: Band 2 "Asset leg." Worst plausible shock: a US–China trade or operating disruption, hitting ~16% of sales and ~37% of long-lived assets. If Dom does not count Chinese plants as an asset leg, China sales under export controls and tariffs still point to 3. China's share of production capacity was not found.
Effect if approved: Total 73.75 → 72.25, rank 18 → 23 (tradable 16 → 21); membership change: no. All four APH proposals together: Total 73.75 → 74.75, tradable rank 16 → 15, membership change YES (APH in, WDC out, subject to the entry gate and exit clock). Computed on a scratch copy of the workbook (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-12-14 via inbox, applied

## 2026-12-13 — STX — R1 Customer Concentration 2 → 5  (confidence Med)
Event: FY2026 10-K risk factors (acc. 0001137789-26-000159): "one customer accounted for approximately 14% of our consolidated revenue." The current 2 rested on an assumed 15-25%+ for top customers. Briefing: per-stock/STX/context-2026-12-13.md.
Why: Band 5 "No customer >15% of revenue." Band 2 needs 40-60%. Against: buyers are few and move together, and the WDC proposal pending since 2026-12-06 chose 4 on similar figures (14% and 13%); a consistent 4 for both is defensible. No backlog figure was found, so the forward-backlog test was not run.
Effect if approved: Total 73.31 → 75.56, rank 20 → 13 (tradable 18 → 13); membership change: YES (STX would re-enter, WDC would fall to 16th and stay inside the hold band). Computed on a scratch copy of the workbook (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-12-14 via inbox, applied at 4 (not 5), to match WDC R1

## 2026-12-13 — ALAB — R1 Customer Concentration 2 → 1  (confidence Med)
Event: FY2025 10-K risk factors: one end customer was more than 70% of 2025 revenue and the top three about 86% (acc. 0001736297-26-000010, read through a summarizing fetch; a news summary agrees). Q3 2026 10-Q: direct Customer A was 53% of revenue and 58% of receivables.
Why: Band 1 "Single customer >60%, or near-single-buyer market structure." On direct customers alone it stays at 2. Check the sentence in the filing before applying.
Effect if approved: Total 73.70 → 72.95, rank 19 → 22 (tradable 17 → 20); membership change: no. Computed on a scratch copy of the workbook (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-12-14 via inbox, applied

## 2026-12-13 — ALAB — M3 Insider Activity 2 → 3  (confidence Med)
Event: Insider sales over the last 12 months are nearly all 10b5-1 plan or tax sales, and the November 2025 discretionary cluster has aged out (massive.com tracker plus cached Form 4s to 2026-05-11; later Form 4s not read). No open-market buys.
Why: Band 3 "Routine selling... No discretionary buying." The rubric treats plan sales as routine regardless of size.
Effect if approved: Total 73.70 → 74.20, rank 19 → 17 (tradable 17 → 16); membership change: no. Both ALAB proposals together: Total 73.70 → 73.45, tradable rank 17 → 17; membership change: no. Computed on a scratch copy of the workbook (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-12-14 via inbox, applied

## 2026-12-14 — NVDA — M2 Relative Strength 3 → 2  (confidence Med-High)
Event: Yahoo adjusted closes to 2026-12-11: 126 trading days, NVDA vs SMH = −6.6pp; 63 days, −18.3pp. Briefing: per-stock/NVDA/context-2026-12-14.md.
Why: Band 2 "Underperforming sector by 5-20%" fits both windows. Dom declined the same move on 2026-12-02 because the 6-month gap had narrowed to −0.5pp; it has since been in band 2 on all seven closes from 12-03 to 12-11 (−5.7pp to −9.9pp). Against: the 6-month gap is only 1.6pp inside the band edge.
Effect if approved: Total 85.17 → 84.67, rank 2 → 2 (tradable 2 → 2); tier ✓✓✓ → ✓✓ (equal-weight sizing, so no weight change); membership change: no. Computed on a scratch copy of the workbook (recalc percentile mode), single change in isolation.
Status: APPROVED by Dom 2026-12-14 via inbox, applied

## 2026-12-14 — RDDT — M1 EPS Revisions 5 → 2  (confidence Med)
Event: Yahoo EPS trend 2026-12-14: FY2027 $7.037 → $6.729 over 90 days (−4.4%), 2 up / 6 down in 30 days; next quarter $1.317 → $1.227 (−6.8%), 1 up / 4 down; current quarter 8 up / 14 down. FY2026 rose $5.383 → $5.503, which is the Q3 print replacing an estimate. Targets cut across Cantor, JPMorgan, Needham and Piper (snippets). Briefing: per-stock/RDDT/context-2026-12-14.md.
Why: Band 2 "Net negative revisions. Some cuts." Every forward period is being cut, after the company warned DAUq could fall a low-double-digit % in Q4. Against: the FY2026 count is net up (17 / 8), which points to band 3 if the print effect is counted.
Effect if approved: Total 73.17 → 71.67, rank 21 → 23 (tradable 19 → 21); membership change: no. Scratch copy of the workbook, recalc percentile mode, single change in isolation.
Status: APPROVED by Dom 2026-12-14 via inbox, applied

## 2026-12-14 — APP — M1 EPS Revisions 3 → 5  (confidence Med)
Event: Yahoo EPS trend 2026-12-14: FY2026 $15.675 → $16.303 over 90 days (+4.0%), 23 up / 0 down in 30 days; FY2027 $20.056 → $20.803 (+3.7%), 18 up / 5 down; current quarter 16 up / 1 down. Q3 beat and an above-consensus Q4 guide (2026-11-04). Briefing: per-stock/APP/context-2026-12-14.md.
Why: Band 5 "Multiple upward revisions. Beat-and-raise pattern. Consensus moving higher." The 3 set on 2026-11-08 rested on stale counts that still held the pre-print cuts. Against: the last 7 days are flat, and FY2027 has 5 cuts in 30 days, which band 4 would also describe.
Effect if approved: Total 71.65 → 72.65, rank 24 → 23 (tradable 22 → 21); membership change: no (APP also has a live entry hold to 2027-02-17). Scratch copy, single change in isolation.
Status: APPROVED by Dom 2026-12-14 via inbox, applied

## 2026-12-14 — NVT — M3 Insider Activity 3 → 4  (confidence Med)
Event: EDGAR insider table: director Herbert K. Parker, code P open-market purchase of 3,000 shares on 2026-11-09, direct, 19,853 held after (Form 4 acc. 0000897069-26-001913). Price about $113.14 (secondary site; not on the EDGAR page), so about $339K. No other open-market buy in the visible rows.
Why: Decision procedure step 1: exactly one insider buying → 4. Against: the dollar amount is modest (dollar size does not downgrade under the rubric), and officer sales from May to August are visible with their 10b5-1 status not shown. Band 4's "selling <5% of holdings" was not sized. Briefing: per-stock/NVT/context-2026-12-14.md.
Effect if approved: Total 73.00 → 73.50, rank 22 → 20 (tradable 20 → 18); membership change: no (entry is rank 15). Scratch copy, single change in isolation.
Status: APPROVED by Dom 2026-12-14 via inbox, applied

## 2026-12-14 — POWL — M1 EPS Revisions 4 → 5  (confidence High)
Event: Yahoo EPS trend 2026-12-14: FY2027 $6.817 → $7.697 over 30 days (+12.9%), FY2028 $8.249 → $9.445; 30-day counts all up (FY2027 5 / 0, next quarter 3 / 0). FQ4 EPS $2.23 vs $1.56 consensus (247wallst), orders $710M (8-K Ex-99.1, 2026-11-16). Briefing: per-stock/POWL/context-2026-12-14.md.
Why: Band 5 "Multiple upward revisions. Beat-and-raise pattern. Consensus moving higher." Against: the company gave no numeric FY2027 guidance, so the "raise" is analysts', not the company's.
Effect if approved: Total 71.58 → 72.08, rank 26 → 24 (tradable 24 → 22); membership change: no. Scratch copy, single change in isolation.
Status: APPROVED by Dom 2026-12-14 via inbox, applied

_All 2026-12-14 proposals together: none changes membership or tier. No change proposed: RDDT D1–D5, M2, M3, R1–R5; APP D1–D5, M3, R1–R5; NVT D1–D5, M1, M2, R1–R4; POWL D1–D5, M2, M3, R1–R4. Flagged, not proposed: APP M2 stays 1 on the 6-month basis (−20.7pp vs IGV, 0.7 points inside band 1) while the 3-month window reads band 5 (+39.4pp); POWL R1 sits at the 15% line on the forward-backlog reading (≥$400M neocloud order ÷ $2.7B backlog); RDDT M3: a secondary site's $8.9M director buy is not on EDGAR's visible rows (back to 2026-09-14), older rows unchecked; APP R4: a Bloomberg Law headline on a securities-suit dismissal (daily watch 12-14) has no docket yet._

## 2026-12-20 — CMI — D4 Capacity 5 → 4  (confidence Medium)
Event: 10-Q Q3 2026 filed 2026-11-05, acc. 0000026172-26-000037, MD&A Liquidity, Capital Expenditures
Why: Band 4 (active expansion): 'We continue to invest in new product lines and targeted capacity expansions. We plan to spend an estimated 1.35 billion to 1.45 billion in 2026 on capital expenditures.' Nine-month capex 741M vs 691M (+7%), below depreciation of 851M. The band-5 case (450M / +20 GW generator program, customer commitments) is in secondary Analyst Day summaries only, in no filing. Second reader read band 3 (steady-state) on the filed company-wide numbers. Left for Dom because the second reader said 3, not 4.
Effect if approved: Total 70.37 → 69.37, rank 27 → 35; membership change: no. Single change in isolation.
Status: APPROVED by Dom 2026-12-28 via inbox, applied

## 2026-12-20 — CMI — R4 Regulatory Risk 4 → 3  (confidence Medium)
Event: 10-Q Q3 2026 filed 2026-11-05, acc. 0000026172-26-000037, Note 11 Legal Proceedings
Why: Band 3 (pending matters disclosed): 'we became subject to shareholder, consumer and third-party litigation regarding the matters covered by the Settlement Agreements'; consent-decree obligations continue; new Electrolyzer Matter (Sept 2026 stop-use, cost not estimable). Second reader read band 2 because the company says these 'could have a material adverse impact' and withholds the immaterial statement it gives for ordinary suits. Matters pending; no accrual disclosed. Left for Dom because the second reader said 2, not 3.
Effect if approved: Total 70.37 → 69.62, rank 27 → 31; membership change: no. Single change in isolation.
Status: APPROVED by Dom 2026-12-28 via inbox, applied at 2 (not 3), matching the second reader

## 2026-12-20 — KEYS — D4 Capacity 3 → 4  (confidence Medium)
Event: 10-K FY2026 filed 2026-12-17, acc. 0001601046-26-000049, Item 7 Liquidity, cash requirements; Item 1A AI-investment risk factor
Why: Band 4 (active expansion): 'we expect capital expenditures to be approximately 275 million in 2027 compared to 139 million in 2026, with increasing capacity and technology investments'; Item 1A says the company is expanding manufacturing capacity. Not 5: no multi-year program or customer commitments. FY26 capex itself was below depreciation, so the step-up is guided, not yet spent. Left for Dom because it would change what the portfolio holds.
Effect if approved: Total 70.49 → 71.49, rank 27 → 24; membership change: YES. Single change in isolation.
Status: APPROVED by Dom 2026-12-28 via inbox, applied

## 2026-12-26 — GEV — M2 Relative Strength 1 → 2  (confidence High)
Event: Yahoo adjusted closes, 2026-12-26
Why: -16.3 points vs XLI over six months. Left for Dom because it would change what the portfolio holds.
Effect if approved: Total 69.42 → 69.92, rank 36 → 30; membership change: YES. Single change in isolation.
Status: DECLINED by Dom 2026-12-28 via inbox — re-measured 2026-12-28, the reading no longer clears band 2

## 2026-12-26 — GEV — M3 Insider Activity 4 → 5  (confidence High)
Event: Yahoo insider transactions (Form 4), 2026-12-26
Why: 1 insider(s) bought on the open market in 12 months. Left for Dom because it would change what the portfolio holds.
Effect if approved: Total 69.42 → 69.92, rank 36 → 30; membership change: YES. Single change in isolation.
Status: APPROVED by Dom 2026-12-28 via inbox, applied

## 2026-12-26 — CMI — M1 EPS Revisions 5 → 2  (confidence High)
Event: Yahoo analyst estimates, 2026-12-26
Why: Next-year EPS consensus -2.0% in 90 days; 1 up, 8 down in 30 days. Left for Dom because it would change what the portfolio holds.
Effect if approved: Total 70.88 → 69.38, rank 25 → 36; membership change: YES. Single change in isolation.
Status: APPROVED by Dom 2026-12-28 via inbox, applied

## 2026-12-26 — CMI — M2 Relative Strength 5 → 1  (confidence High)
Event: Yahoo adjusted closes, 2026-12-26
Why: -27.0 points vs XLI over six months. Left for Dom because it would change what the portfolio holds.
Effect if approved: Total 70.88 → 68.88, rank 25 → 43; membership change: YES. Single change in isolation.
Status: APPROVED by Dom 2026-12-28 via inbox, applied

## 2026-12-26 — TT — M2 Relative Strength 3 → 2  (confidence High)
Event: Yahoo adjusted closes, 2026-12-26
Why: -10.7 points vs XLI over six months. Left for Dom because it would change what the portfolio holds.
Effect if approved: Total 70.43 → 69.93, rank 27 → 29; membership change: YES. Single change in isolation.
Status: APPROVED by Dom 2026-12-28 via inbox, applied

## 2026-12-26 — HPE — M2 Relative Strength 3 → 5  (confidence High)
Event: Yahoo adjusted closes, 2026-12-26
Why: +43.7 points vs SMH over six months. Left for Dom because it would change what the portfolio holds.
Effect if approved: Total 68.23 → 69.23, rank 48 → 37; membership change: YES. Single change in isolation.
Status: APPROVED by Dom 2026-12-28 via inbox, applied

## 2026-12-26 — RMBS — M2 Relative Strength 1 → 4  (confidence High)
Event: Yahoo adjusted closes, 2026-12-26
Why: +8.7 points vs SMH over six months. Left for Dom because it would change what the portfolio holds.
Effect if approved: Total 69.63 → 71.13, rank 33 → 25; membership change: YES. Single change in isolation.
Status: APPROVED by Dom 2026-12-28 via inbox, applied at 3 (not 4), today's re-measurement

## 2026-12-27 — VST — D2 Supply Chain Position 5 → 4  (confidence Medium)
Event: 8-K 2026-12-22 acc. 0001140361-26-049274; 10-Q Q3 2026 filed 2026-11-09, acc. 0001692819-26-000025; per-stock/VST/context-2026-12-27.md
Why: Band 4 (upstream, 2-4 viable competitors, pricing firming, tight capacity): 12,529 MW cleared PJM at 337.83 per MW-day, the price cap, but Constellation and Talen sell the same product. Second reader read band 3: wholesale prices 'generally move with natural gas prices' and most of the ~50 GW fleet is gas and coal. Left for Dom because the second reader said 3, not 4.
Effect if approved: Total 69.69 → 68.69, rank 30 → 37; membership change: no. Single change in isolation.
Status: APPROVED by Dom 2026-12-28 via inbox, applied

## 2026-12-27 — VST — R4 Regulatory Risk 4 → 2  (confidence Medium)
Event: 10-Q Q3 2026 filed 2026-11-09, acc. 0001692819-26-000025, Moss Landing 300 Battery Fire note; per-stock/VST/context-2026-12-27.md
Why: Band 2 (material litigation or active regulatory investigations): 'We are also responding to various regulatory bodies, including the California Public Utilities Commission, the EPA, and others investigating the incident. Several lawsuits have been filed'. Case for 3: booked costs (175M cleanup, 269M write-down) are small against 7.1-7.5B of EBITDA. Both readings 2; investigations still open. Left for Dom because the event behind it is not final yet.
Effect if approved: Total 67.44 → 65.94, rank 45 → 61; membership change: no. Single change in isolation.
Status: APPROVED by Dom 2026-12-28 via inbox, applied

## 2026-12-27 — TT — D4 Capacity 5 → 4  (confidence Medium)
Event: 10-Q Q3 2026 filed 2026-10-29, acc. 0001628280-26-068122, Investing Activities; per-stock/TT/context-2026-12-27.md
Why: Band 4 (active expansion): applied capacity about 4x in four years (conference transcript, not a filing) and 822.9M of acquisitions. Second reader read band 3: nine-month capex 264.2M vs 277.2M a year earlier, about 1.5% of revenue, no buildout program in the filings. Baltimore Aircoil not counted (pending). Left for Dom because the second reader said 3, not 4.
Effect if approved: Total 70.43 → 69.43, rank 27 → 30; membership change: no. Single change in isolation.
Status: APPROVED by Dom 2026-12-28 via inbox, applied at 3 (not 4), matching the second reader

## 2026-12-27 — TT — D5 AI Buildout Tie 4 → 3  (confidence Low)
Event: 10-Q Q3 2026 filed 2026-10-29, acc. 0001628280-26-068122 (no hyperscaler share disclosed); per-stock/TT/context-2026-12-27.md
Why: Band 3 (selling to hyperscalers but not concentrated): management says it works with all of them, with capacity agreements with some (transcript). Data centers were about 10% of sales (Barclays via press, January). Band 4 needs an anchor at 15-30% or several at 5-15%; nothing shows either. Both readings 3, but no filing sentence decides it. Left for Dom because confidence is below medium.
Effect if approved: Total 70.43 → 69.43, rank 27 → 30; membership change: no. Single change in isolation.
Status: APPROVED by Dom 2026-12-28 via inbox, applied

## 2026-12-27 — TT — R2 Geographic Risk 4 → 5  (confidence Medium)
Event: 10-K FY2025 acc. 0001628280-26-005731; 10-Q Q3 2026 filed 2026-10-29, acc. 0001628280-26-068122, segment note; per-stock/TT/context-2026-12-27.md
Why: Band 5 (no single shock impairs >10% of revenue): 'Approximately 75% of our net revenues in 2025 were derived inside the U.S.' Worst shock: a US-China trade break, about 1.8% of revenue, and all of Asia Pacific is only 5.3%. Band 4 needs >25% shipped to a risk geography. 3 of 38 plants are in China. Both readings 5. Left for Dom because it would change what the portfolio holds.
Effect if approved: Total 70.43 → 71.18, rank 27 → 24; membership change: YES. Single change in isolation.
Status: APPROVED by Dom 2026-12-28 via inbox, applied

## 2026-12-27 — TT — R4 Regulatory Risk 4 → 3  (confidence Medium)
Event: 10-Q Q3 2026 filed 2026-10-29, acc. 0001628280-26-068122, Note 18 and Part II Item 1; per-stock/TT/context-2026-12-27.md
Why: Band 3 (pending matters disclosed but immaterial): 'pending legal matters are not expected to have a material adverse impact'. Second reader read band 2: Note 18 carves asbestos out of that opinion; the court's non-binding estimate is 742.5M against a 545M plan. HVAC price-fixing class actions (E.D. Mich. 2:26-cv-10949) are allegations with a dismissal motion pending. Left for Dom because the second reader said 2, not 3.
Effect if approved: Total 70.43 → 69.68, rank 27 → 29; membership change: no. Single change in isolation.
Status: APPROVED by Dom 2026-12-28 via inbox, applied

## 2026-12-27 — WYFI — R1 Customer Concentration 1 → 2  (confidence Medium)
Event: 10-Q Q3 2026 filed 2026-11-10, acc. 0001213900-26-117728; 8-K 2026-12-23 acc. 0001213900-26-132512; per-stock/WYFI/context-2026-12-27.md
Why: Band 2 (top customer 40-60%): Nscale's 865M lease is about 55% of pre-cut backlog (forward reading governs); the largest customer was about 39% of nine-month revenue. The former anchor behind the old rating has left. Both readings 2, but the 12-23 cloud cut is not quantified and can raise Nscale's share. Left for Dom because the event behind it is not final yet.
Effect if approved: Total 46.12 → 46.88, rank 172 → 167; membership change: no. Single change in isolation.
Status: APPROVED by Dom 2026-12-28 via inbox, applied

## 2026-12-27 — WYFI — R2 Geographic Risk 5 → 3  (confidence Low)
Event: 10-K FY2025 acc. 0001213900-26-034341, geographic note; 8-K 2026-12-23 acc. 0001213900-26-132512; per-stock/WYFI/context-2026-12-27.md
Why: Band 3, closest fit (one concentration leg plus a policy overhang): Iceland was 69.2M of 79.2M FY2025 revenue (87%); worst shock is US limits on GPU cloud services run from overseas, and the 8-K blames 'evolving regulatory requirements' without naming the rule. Both readings 3. Left for Dom because confidence is below medium.
Effect if approved: Total 46.12 → 44.62, rank 172 → 174; membership change: no. Single change in isolation.
Status: APPROVED by Dom 2026-12-28 via inbox, applied

## 2026-12-30 — RMBS — R4 Regulatory Risk 4 → 1  (confidence Medium)
Event: 10-Q filed 2026-10-26, acc. 0001193125-26-431941, Part II Item 1A (DOJ Antitrust Division criminal grand jury subpoena); context-2026-12-30.md
Why: Band 1 names DOJ antitrust: Rambus has been answering a US criminal antitrust grand jury subpoena since Q1 2026, and Korea has a parallel criminal price-fixing probe. No charges in either. The case for 2: the filing does not say whether Rambus is a target. The old 4 rested on 'no material disclosed overhang'. Left for Dom because the event behind it is not final yet.
Effect if approved: Total 70.63 → 68.38, rank 24 → 38; membership change: no. Single change in isolation.
Status: APPROVED by Dom 2026-12-31 via inbox, applied

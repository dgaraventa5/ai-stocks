# NVDA — catalysts watchlist

Forward-looking events that could move the thesis. Use the thesis.md §8 table as the canonical list; this file is for lower-priority items and ad-hoc capture.

| Date | Event | Why it matters |
|---|---|---|
| 2026-12-17 | Commerce Secretary before Senate Banking (moved from 12-10; public per CNBC and HuffPost, transcribed interview per CBS) | Commerce's handling of Megaspeed. R4. Source: `context-2026-12-14.md` |
| ~Late Feb 2027 | Q4 FY27 earnings call, the first since the reinstatement | Clears exit condition 1. Watch for rental-model accounting, FY28 growth guide (~75%), neocloud funding. |
| ~Mar 2027 | FY2027 10-K and PwC's internal-control opinion | An adverse opinion is likely if the weaknesses are not remediated; an auditor change would be an 8-K Item 4.01. |
| Open | Reported halt of China-legal chips (Reuters 2026-12-15) | China and Hong Kong were 9.5% of Q3 revenue. Watch for an NVIDIA statement, duration, or a guidance change. R2. Source: `context-2026-12-15.md` |
| Late Feb 2027 | Receivables, payment terms and Oracle's supplier loan draws | Whether growth is leaning on NVIDIA's own credit. R3. Source: `context-2026-12-15.md` |
| Open | Rental model for smaller cloud providers (CEO testimony 2026-12-10) | Scope, start date and revenue effect undisclosed. Moves revenue from sale to rent and assets onto NVIDIA's balance sheet. Growth inputs, R3. |
| Open | Taiwan deliveries review, one customer (10-Q Note 10) | Fines "reasonably possible and could be material"; self-report if a violation is found. R4, R2. |
| Open | SEC, DOJ, Commerce and state investigations (confirmed in the 10-Q, 2026-12-09); N.D. Cal. grand jury subpoena dated December 2025 | A Wells notice, charge or settlement naming NVIDIA. R4 is already 1. |
| Open | Suits: *Kistenmacher* (5:26-cv-13448), *Lee* (3:26-cv-14120), *Lynn* (Section 11, bonds); derivative: *Vanegas*, *Schnipper*, *Jennis* (Delaware), *Arrington*, *Sherrill* | Lead plaintiff, then motions to dismiss. Allegations only. R4. |
| Mar or May 2027 (sources conflict) | SMCI-linked criminal trial, SDNY | Testimony on Megaspeed and NVIDIA's vetting. R4. |
| By ~2027-02-23 | S&P CreditWatch Negative resolution (placed 2026-11-25, about 90 days) | Downgrade of AA; read-through to the $118B guarantee ceiling. R3. |
| Open | California AG subpoena (2026-11-19) and Missouri AG inquiry | Both say they continue after the reinstatement. R4. |
| 2027-01-08 | Kistenmacher lead-plaintiff motions due (single source) | R4. |
| Late Nov 2026 | Anthropic IPO; a secondary source (Leverage Shares, 2026-11-13) says the amended S-1 of 2026-11-10 lists a ~$10B NVIDIA private-placement purchase — not verified against the S-1 | Circular-financing perimeter. |
| Jan 2027 | 120th Congress organizes; Wyden (Finance) / Neal (W&M) H200 probe gains subpoena power | Probe opened 2026-11-12 calls the 25% §232 levy an unconstitutional export tax and ordered Commerce to preserve Nvidia records; expect document subpoenas in Q1 2027. R4. Source: [Wyden–Neal letter](https://www.wyden.senate.gov/imo/media/doc/11122026wydenneallettertolutnickonnvidia.pdf); `reports/Democratic Congress AI implications.md` |
| Lame duck (Nov–Dec 2026) | FY2027 NDAA final conference text | Confirms whether GAIN AI / Chip Security / AI OVERWATCH were dropped again (single-source report). Source: [Nextgov](https://www.nextgov.com/artificial-intelligence/2025/10/ai-export-control-bill-passes-senate-ndaa-amendment/408762/); FY27 drop single-source, [Crypto Briefing](https://cryptobriefing.com/nvidia-chip-restrictions-unlikely-final-ndaa/); `reports/Democratic Congress AI implications.md` |
| Spring–fall 2027 | FY2028 NDAA markup + conference under a Democratic Congress | Likeliest vehicle for *enacted* chip-export constraints; GAIN AI already passed the Senate 77–20 in the FY26 NDAA before dying in conference. Source: [Nextgov](https://www.nextgov.com/artificial-intelligence/2025/10/ai-export-control-bill-passes-senate-ndaa-amendment/408762/); FY27 drop single-source, [Crypto Briefing](https://cryptobriefing.com/nvidia-chip-restrictions-unlikely-final-ndaa/); `reports/Democratic Congress AI implications.md` |
| Open | Wachtell Lipton board investigation findings | Whether secrets or controls were compromised. R4, possibly D3. |

## Resolved

| Date | Event | Outcome |
|---|---|---|
| 2026-12-10 | Beijing H200 import approval | Moot: the 10-Q (filed 12-09) says H200 shipments to China have stopped and no successor licence is being sought. |
| 2026-12-09 | Q3 FY27 10-Q (due 12-04, filed late) | No restatement; material weaknesses stand; SEC, DOJ, Commerce and state probes confirmed; top direct customer 14%. |
| 2026-12-01 to 12-10 | CEO and General Counsel testimony (House 12-01/02, Senate Banking 12-03, House Intelligence 12-10) | Lawmakers of both parties dissatisfied; no subpoena or referral found. |
| 2026-11-22 | Permanent CEO question | Board reinstated Huang as President, CEO and director (8-K 5.02, acc 0001045810-26-000090), reversing its 11-17 statement; independent committee investigation continues. |
| 2026-11-23 | Megaspeed Entity List decision | BIS listed seven entities including Megaspeed, effective 11-23 (FR doc. 2026-23999); NVIDIA not mentioned. DOJ investigation of Megaspeed continues. |
| 2026-11-17 | Q3 FY27 print, Kress's first call as interim CEO | Beat-and-raise; demand outpacing supply; FY28 ~75% growth; Q4 GM 71–72% guided as the trough; TTM FCF conversion 66%, DSO 64. Reviewed in `context-2026-11-19.md`. |

## Special-situation watch (opened 2026-11-12, Dom)

Opened after the CEO resignation (`context-2026-11-12.md`). Run by `/special-situation NVDA` (see `.claude/commands/special-situation.md`).

**Schedule (Pacific):**
- **Thu 2026-11-19, 07:00** — one-off post-earnings review (`/special-situation NVDA post-print`), after `/daily-watch` briefs the 11-17 print and re-scores after the 11-18 close. Re-computes the open M1, M2 and R4 proposals on post-print data.
- **Every Monday, 07:00** — biweekly check (`/special-situation NVDA`): researches only when the newest NVDA briefing is 10+ days old, so it works out to about every two weeks and never duplicates a fresh briefing.
- **Any day** — `/daily-watch` covers same-day events for NVDA as a holding (news, 8-Ks, earnings).

**Open items (search each run; updated 2026-12-14):** Wachtell Lipton board-investigation findings · Commerce Secretary at Senate Banking 12-17 · rental model for smaller clouds (scope, start, revenue) · Taiwan deliveries review · S&P CreditWatch outcome · PwC / auditor change · SEC, DOJ, Commerce and state probes (any action naming NVIDIA) · California and Missouri AG inquiries · securities and derivative suits · Megaspeed and SDNY/Supermicro trial · neocloud financing and 2028 estimate cuts.

**Exit conditions (all must hold):** a permanent CEO is named and has been in post through one earnings call; the board investigation has reported; no congressional or agency action naming NVIDIA is pending. Then Dom retires the watch (disable the `ai-stocks-nvda-watch` task) and NVDA returns to the `/rating-research` rotation.

*Dom's reading of condition 1 (2026-12-02, via inbox):* the reinstated CEO (8-K 5.02, acc 0001045810-26-000090, 2026-11-22) counts as the permanent CEO. Condition 1 clears after the next earnings call (about late February 2027); conditions 2 and 3 still apply.

*Dom's decision on the ICFR material weaknesses (2026-12-04, via inbox):* keep holding NVDA on the model; no manual override. The NT 10-Q of 2026-12-04 (acc 0001045810-26-000095; `context-2026-12-04.md`) discloses material weaknesses in internal control, and the FY2026 ICFR conclusions and PwC's ICFR opinion are no longer to be relied on. R4 is already 1, so the score cannot price this. Watch the 10-Q, due about 2026-12-09.

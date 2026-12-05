# NVDA — catalysts watchlist

Forward-looking events that could move the thesis. Use the thesis.md §8 table as the canonical list; this file is for lower-priority items and ad-hoc capture.

| Date | Event | Why it matters |
|---|---|---|
| 2026-12-01 | Huang closed-door transcribed interview, three House committees | Scope of export-compliance questions; whether NVIDIA becomes a target. R4. Source: `context-2026-11-30.md` |
| 2026-12-02 | General Counsel Teter before the same House panels | As above. R4. |
| By 2026-12-04 | Q3 FY27 10-Q | Whether it discloses the reported SEC inquiry, the Kistenmacher/Vanegas suits, DSO/extended-terms detail, top-customer %. R4, R1, R3. |
| Open | SEC civil probe (WSJ 2026-11-17; accounting issues, Reuters 2026-11-20; unconfirmed) | Company confirmation (the 10-Q is the first chance) or a Wells notice. R4 is already 1; watch Quality inputs and D3. |
| By ~2027-02-23 | S&P CreditWatch Negative resolution (placed 2026-11-25, about 90 days) | Downgrade of AA; read-through to the $118B guarantee ceiling. R3. |
| Open | California AG subpoena (2026-11-19) and Missouri AG inquiry | Both say they continue after the reinstatement. R4. |
| 2027-01-08 | Kistenmacher lead-plaintiff motions due (single source) | R4. |
| Open | *Kistenmacher v. NVIDIA* class action / *Vanegas* derivative (N.D. Cal., ~2026-11-09) | Lead-plaintiff stage, then motion to dismiss. R4. |
| Late Nov 2026 | Anthropic IPO; a secondary source (Leverage Shares, 2026-11-13) says the amended S-1 of 2026-11-10 lists a ~$10B NVIDIA private-placement purchase — not verified against the S-1 | Circular-financing perimeter. |
| 2026-12-03 | Huang, public hearing, Senate Banking, 10:00 ET | Bipartisan oversight trajectory; sworn public answers on Megaspeed and China. R4. Source: `context-2026-11-30.md` |
| 2026-12-10 | Commerce Secretary before Senate Banking (date requested by the chair) | Commerce's handling of Megaspeed. R4. |
| Jan 2027 | 120th Congress organizes; Wyden (Finance) / Neal (W&M) H200 probe gains subpoena power | Probe opened 2026-11-12 calls the 25% §232 levy an unconstitutional export tax and ordered Commerce to preserve Nvidia records; expect document subpoenas in Q1 2027. R4. Source: [Wyden–Neal letter](https://www.wyden.senate.gov/imo/media/doc/11122026wydenneallettertolutnickonnvidia.pdf); `reports/Democratic Congress AI implications.md` |
| Lame duck (Nov–Dec 2026) | FY2027 NDAA final conference text | Confirms whether GAIN AI / Chip Security / AI OVERWATCH were dropped again (single-source report). Source: [Nextgov](https://www.nextgov.com/artificial-intelligence/2025/10/ai-export-control-bill-passes-senate-ndaa-amendment/408762/); FY27 drop single-source, [Crypto Briefing](https://cryptobriefing.com/nvidia-chip-restrictions-unlikely-final-ndaa/); `reports/Democratic Congress AI implications.md` |
| Spring–fall 2027 | FY2028 NDAA markup + conference under a Democratic Congress | Likeliest vehicle for *enacted* chip-export constraints; GAIN AI already passed the Senate 77–20 in the FY26 NDAA before dying in conference. Source: [Nextgov](https://www.nextgov.com/artificial-intelligence/2025/10/ai-export-control-bill-passes-senate-ndaa-amendment/408762/); FY27 drop single-source, [Crypto Briefing](https://cryptobriefing.com/nvidia-chip-restrictions-unlikely-final-ndaa/); `reports/Democratic Congress AI implications.md` |
| Open | Wachtell Lipton board investigation findings | Whether secrets or controls were compromised. R4, possibly D3. |
| Open | Any BIS/DOJ action naming NVIDIA as a target; DOJ witness subpoena (CBS, one source, unconfirmed) | R2 penalty leg. R4 is already 1. |
| Open | Beijing H200 import approval (600k units in Hong Kong) | Upside optionality on a $0-China guide. |

## Resolved

| Date | Event | Outcome |
|---|---|---|
| 2026-11-22 | Permanent CEO question | Board reinstated Huang as President, CEO and director (8-K 5.02, acc 0001045810-26-000090), reversing its 11-17 statement; independent committee investigation continues. |
| 2026-11-23 | Megaspeed Entity List decision | BIS listed seven entities including Megaspeed, effective 11-23 (FR doc. 2026-23999); NVIDIA not mentioned. DOJ investigation of Megaspeed continues. |
| 2026-11-17 | Q3 FY27 print, Kress's first call as interim CEO | Beat-and-raise; demand outpacing supply; FY28 ~75% growth; Q4 GM 71–72% guided as the trough; TTM FCF conversion 66%, DSO 64. Reviewed in `context-2026-11-19.md`. |

## Special-situation watch (opened 2026-11-12, Dom)

Opened after the CEO resignation (`context-2026-11-12.md`). Run by `/special-situation NVDA` (see `.claude/commands/special-situation.md`).

**Schedule (Pacific):**
- **Thu 2026-11-19, 07:00** — one-off post-earnings review (`/special-situation NVDA post-print`), after `/daily-watch` briefs the 11-17 print and re-scores after the 11-18 close. Re-computes the open M1, M2 and R4 proposals on post-print data.
- **Every Monday, 07:00** — biweekly check (`/special-situation NVDA`): researches only when the newest NVDA briefing is 10+ days old, so it works out to about every two weeks and never duplicates a fresh briefing.
- **Any day** — `/daily-watch` covers same-day events for NVDA as a holding (news, 8-Ks, earnings).

**Open items (search each run):** Wachtell Lipton board-investigation findings · House interviews 12-01/02 and Senate Banking 12-03 · S&P CreditWatch outcome · California and Missouri AG inquiries · SEC civil probe confirmation · Kistenmacher/Vanegas suits · DOJ witness subpoena and any BIS, DOJ or SEC action naming NVIDIA (not just customers) · Megaspeed and SDNY/Supermicro probe outcomes · Beijing H200 import approval · Hu v. NVIDIA (5:26-cv-05496) complaint substance.

**Exit conditions (all must hold):** a permanent CEO is named and has been in post through one earnings call; the board investigation has reported; no congressional or agency action naming NVIDIA is pending. Then Dom retires the watch (disable the `ai-stocks-nvda-watch` task) and NVDA returns to the `/rating-research` rotation.

*Dom's reading of condition 1 (2026-12-02, via inbox):* the reinstated CEO (8-K 5.02, acc 0001045810-26-000090, 2026-11-22) counts as the permanent CEO. Condition 1 clears after the next earnings call (about late February 2027); conditions 2 and 3 still apply.

*Dom's decision on the ICFR material weaknesses (2026-12-04, via inbox):* keep holding NVDA on the model; no manual override. The NT 10-Q of 2026-12-04 (acc 0001045810-26-000095; `context-2026-12-04.md`) discloses material weaknesses in internal control, and the FY2026 ICFR conclusions and PwC's ICFR opinion are no longer to be relied on. R4 is already 1, so the score cannot price this. Watch the 10-Q, due about 2026-12-09.

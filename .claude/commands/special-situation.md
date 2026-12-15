---
description: Temporary close watch on one name while a live situation unfolds — fresh briefing every ~2 weeks plus post-event reviews
---

A **special situation** is a name whose story is moving faster than the rule-12
90-day rotation can follow: a CEO exit, an investigation, a transformative deal.
This job gives it its own cadence until the situation settles, then hands it
back to `/rating-research`. Normally an unattended scheduled run: **read
`docs/ops/scheduled-runs.md` and follow its run sequence and limits exactly.**
It does not refresh objective inputs.

Arguments: `$ARGUMENTS` = `{TICKER} [post-print]`.

- `{TICKER}` alone: the **biweekly** check. It researches only when the
  newest `per-stock/{T}/context-*.md` is **10 or more days old**. A briefing
  written in the meantime (by `/daily-watch`, an earnings briefing or an
  attended session) resets the clock.
- `{TICKER} post-print`: always researches. Used for a one-off review after an
  earnings report or a scheduled event.

Active watches, their exit conditions and their tasks are listed in
`per-stock/{T}/catalysts-watchlist.md` under "Special-situation watch".

## 1. Preflight

`python3 scripts/scheduled_run.py preflight --job special-{t}` (ticker in
lower case). Exit 75 → run it again; exit 1 → notify with the printed problems
and stop.

Then `python3 scripts/scheduled_run.py branch`.

## 2. Decide whether to research

Find the newest `per-stock/{T}/context-YYYY-MM-DD.md`. In biweekly mode, if it
is under 10 days old, log
`skipped — newest briefing {date} ({n} days old)`, land and merge the log line,
release the lock and stop. No Notion page and no notification on a skip.

## 3. Research

Run `/refresh-context {T}` in full: mental model first, filings, transcript,
news, and the 2b/2c/2d/2e checks. It writes `per-stock/{T}/context-{date}.md`.
For the news, start from `python3 scripts/news_watch.py --tickers {T} --from
{date of the previous briefing} --to {today}`: a dated headline list for the
whole gap. Confirm each material item from its publisher before using it.
Exit 1 means the news side is UNCHECKED; say so in the briefing.
Search specifically for every open item in the name's "Special-situation
watch" list (e.g. for NVDA: permanent CEO named, the board investigation's
findings, congressional testimony, any agency action naming the company,
China import approvals). Use the current year in every query. Append news-log
lines for anything material, and update the catalysts table: move resolved
items to resolved, add new dated ones.

**Skip refresh-context's objective-input step.** `/daily-watch` and
`/weekly-scan` own those inputs.

## 4. Re-rate

Compare D1–D5 and R1–R5 against `templates/rating-rubric-and-workflow.md` using
the new briefing, and follow the protocol's "Rating changes". While the
situation is open most events are not final, so `apply_ratings.py` will leave
those for Dom. For an open proposal on this name whose evidence no longer
holds, change its `Status:` line to `WITHDRAWN {date}: <why>`. Never edit an
`APPROVED` or `DECLINED` entry. Never move a rating to cross a tier or rank
threshold. If a rating changed, run `python3 scripts/recalc_watchlist.py --sync`.

## 5. Exit check

Read the watch's exit conditions. If **all** are met, say so at the top of the
report: "the {T} special-situation watch can be retired". Retiring it is Dom's
decision; it means disabling the scheduled task and marking the watch closed in
the catalysts file. Never disable or delete a scheduled task from a run.

## 6. Land and report

Per the protocol: the inbox step (3b), test, `land`, `merge`, confirm the
deploy. Then publish a
Notion page `{T} Special Situation — {date}` under the protocol's parent page.
Open with what changed since the last briefing, in plain English with sources.
Then the rating changes and anything left for Dom, the open items still unresolved,
and the exit-check result. Then send one notification, for example
"NVDA watch: CEO search still open; R4 proposal re-confirmed, M1 now 4→4; 2 items need you".
Always finish with `python3 scripts/scheduled_run.py release --job special-{t}`.

---
description: Weekly research rotation — fresh briefings for holdings and the top 40, and the rating changes they support
---

Refresh the research behind the oldest subjective ratings (CLAUDE.md rule 12).
Normally an unattended scheduled run: **read `docs/ops/scheduled-runs.md` and
follow its run sequence and limits exactly.**

## 1. Preflight

`python3 scripts/scheduled_run.py preflight --job rating-research`

## 2. Pick the names (4 per run; `$ARGUMENTS` overrides with explicit tickers)

```bash
python3 scripts/audit_rating_integrity.py --summary
python3 scripts/audit_rating_integrity.py --stalest 12
```

`--stalest` is already in order: gate violations, queued names, then holdings
and the top 40 by age (the 90-day rotation, Dom 2026-12-14), then everyone
else. Take the first four, except that a holding or top-25 name about to enter
with a briefing over 30 days old goes ahead of the rest (the rule-35 entry
gate would defer it). Names outside the rotation need no slot of their own:
earnings refresh them, and material events queue them.

Also list entry holds in `00-master/entry-holds.json` expiring within 10 days;
a name on that list takes a slot, because its hold lapsing makes it buyable.

Expired proposals come back here: `python3 scripts/dom_inbox.py expire --dry-run`
and the `EXPIRED` Status lines from the last 14 days. A held or top-25 name
whose proposal expired unanswered ranks with group 2 above; re-propose on
fresh data or say the reading no longer holds.

## 3. Research each name — one at a time, per ticker, no sector shortcuts

Run `/refresh-context {T}` in full for each (mental model first, then filings,
transcript, news, the FCF-conversion check, the expectations flag and the
capitulation flag). It writes `per-stock/{T}/context-{date}.md`. Append the
news-log lines for anything material it surfaced. Use parallel subagents for
the reading, but serialize SEC and Yahoo calls.

## 4. Re-rate

Compare D1–D5 and R1–R5 against the rubric at
`templates/rating-rubric-and-workflow.md` using the fresh briefing (momentum is
measured, not judged). Where the evidence fits a different band, follow the
protocol's "Rating changes": second reading, then `apply_ratings.py rate`.
Say "no change" explicitly for a name whose ratings all hold — that is a
result. Re-score once at the end: `python3 scripts/recalc_watchlist.py --sync`.

Apply the absolute rubric, not relative ranking. Never move a rating in order
to cross a tier or rank threshold. For a hold about to expire, state whether
the event behind it has resolved (Dom decides whether to renew).

## 5. Land and report

Per the protocol, including the inbox step (3b) before landing. Notion page `Rating Research — {date}`:

- **What I looked at** — the names and why each was picked.
- Per name: what changed since the last briefing, in three or four sentences,
  with sources.
- **Ratings changed** — ticker, dimension, old → new, one-line reason, undo id.
- **Needs you** — changes `apply_ratings.py` left for Dom, with its reason.
- **Holds expiring** — and whether each still looks warranted.
- **Queue** — how many names in the 90-day rotation are overdue.
- **Inbox** — the `dom_inbox.py summary` line and the Dom inbox table link.

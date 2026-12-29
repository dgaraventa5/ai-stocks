# Scheduled runs — shared protocol (CLAUDE.md rule 37)

Four unattended jobs keep research and scores current, plus temporary special-situation watches on single names. Each is a project
skill; the desktop scheduler only holds a thin prompt that invokes it.

| Job (`--job`) | Skill | Schedule (Pacific) | What it does |
|---|---|---|---|
| `daily-watch` | `/daily-watch` | Mon–Fri 15:45 | Earnings sentinel (briefing, then mechanical re-score) + news and filing watch on holdings ∪ top 25 (sleeve names in the book count as holdings, rule 41) |
| `weekly-scan` | `/weekly-scan` | Sat 08:00 | Full-watchlist filing scan, objective refresh, portfolio pipeline, weekly mark |
| `rating-research` | `/rating-research` | Sun 08:00 | Fresh briefings for holdings and the top 40 on a 90-day clock, plus queued names; applies the rating changes they support |
| `quarterly-rescore` | `/rescore-quarterly` | 22nd of Feb, May, Aug, Nov at 12:00 | Refreshes rows over 90 days old, re-baselines the EW benchmark, writes the rescore and calibration reports |
| `special-{t}` (temporary) | `/special-situation {T}` | Per watch; NVDA: Mon 07:00 biweekly check + one-off 2026-11-19 07:00 | Close watch on one name during a live situation: briefing when the newest is 10+ days old, re-computed proposals, exit check. Research only — no scoring chain. Active watches are listed in each name's `catalysts-watchlist.md` |

**Where they run: this Mac, in their own folder** — `.cache/run-checkout`
inside the main checkout, a separate clone that preflight resets to the latest
`main` every time (2026-12-14; sharing the main checkout let another session's
branch refuse eleven runs in a row). Never a cloud session: cloud sandboxes
block Yahoo and SEC. The Claude desktop app must be open and the Mac awake; a
missed run fires at the next launch. The lock, the list of unfinished work,
`tracking/live/` and the sentinel's memory stay in the main checkout, and the
scripts find them there by themselves.

## Autonomy (Dom, 2026-12-14: "eliminate all roadblocks and unnecessary input")

A scheduled run MAY, without asking:
- write briefings (`per-stock/{T}/context-{date}.md`), news-log lines, cached filings;
- refresh objective inputs and run the scoring chain, including a model event
  (`refresh_targets.py`) when membership changes or an exit clock confirms;
- change a rating through `momentum_ratings.py` and `apply_ratings.py`, which
  decide whether the change is a run's to make (see "Rating changes");
- fix data from a filing, with the source cited: `capacity-mw.json`,
  `filing-overrides.json`, a corrupt input. Then close any matching
  `data_fix` ask with what was done;
- ADD a rule-35 entry hold for a not-held name (a hold only delays a buy);
- write the three-sentence thesis for a name that joined the Targets without
  one (rule 39);
- commit, open a PR, merge it once CI passes, and confirm the site deployed.

A scheduled run MUST NOT:
- write a rating by any other route, or edit the Rating Audit by hand;
- remove, shorten or extend an entry hold; edit CLAUDE.md, the rubric,
  methodology bands or cohort membership;
- place a trade. Never call a Robinhood order/write tool, never run
  `execute_ticket.py --confirm` (rule 29), never change `auto_tickets`;
- touch `~/.hermes`, other sessions' branches, worktrees or untracked files.

**Dom decides only:** a change to what the portfolio holds, the rubric or
method, which companies are on the list, and money. Anything else a run can
settle from a filing, it settles.

Tickets: automatic tickets are off (`execution.auto_tickets`, Dom
2026-11-20). When they are on, a model event's ticket trades at the next 06:35
executor run, less any buy `scripts/ticket_data_check.py` leaves off.

## Rating changes

- **Momentum (M1–M3)** is measured: `python3 scripts/momentum_ratings.py`.
  Never propose or argue one by hand. Recent IPOs keep M2 at 3 until 126
  shared trading days. Rule 40 (`scripts/momentum_bypass.py`) lets `ANT`,
  and OpenAI once its ticker is added on IPO day, use the post-IPO window
  vs the sector ETF after 10 sessions; `momentum_50dma.py` fills ANT's
  50DMA % with the expanding-mean proxy until the 60-day floor. Automated
  runs still skip ANT's subjective ratings (`CONFLICTED`); 50DMA % is
  objective and is written.
- **Every other dimension** needs a filing and two readings that agree:
  1. Rate the dimension from the new briefing and the rubric.
  2. Give a fresh subagent the briefing, the filing link and the rubric
     section for that one dimension. Do not tell it the current rating, your
     rating, or that a change is being considered. Ask for a rating 1–5, the
     band it matched and the sentence in the filing that decides it.
  3. Run it. Always pass the second reading exactly as given:

  ```bash
  python3 scripts/apply_ratings.py rate --ticker NOW --dim R1 --to 4 --second 4 --final --confidence High --source "10-K 2026-01-29, acc. ..., Note 17" --why "Band 4: ..."
  ```

  `--final` means the event is over: not for a pending ruling, vote, deal or
  investigation. The script applies the change, or writes the proposal for
  Dom itself when the readings differ, the evidence is thin, or the change
  would alter the holdings. That test matches `refresh_targets.py`: a name
  kept out by the entry gate is not an entry, and a Frontier Lab Sleeve name
  is not an exit. A change that lifts a name whose only block is a stale
  briefing still goes to Dom, because the next briefing would let it in. Do not re-run it to get a different answer, and
  do not append proposals by hand.
- Re-score once after all changes: `python3 scripts/recalc_watchlist.py --sync`.
- **Undo:** the weekly report lists every change applied that week
  (`apply_ratings.py recent`). Dom says which to undo in any session:
  `python3 scripts/apply_ratings.py undo <id> --note "..."`, then re-score.
  The same value is not applied again for 60 days.

## Run sequence (every job)

1. **Preflight.** `cd .cache/run-checkout` first if that folder exists. Then,
   with a 600000 ms timeout:
   `python3 scripts/scheduled_run.py preflight --job <job>`.
   It waits for another run to finish, for the New York close, and for SEC,
   Yahoo or GitHub to come back, for up to three hours.
   - **Exit 75** — still waiting. Run the same command again, as often as it
     takes. This is normal and nobody needs to know.
   - **Exit 0** — `cd` to the `folder` it prints and stay there for the whole
     run; use that folder's absolute path with the file tools.
   - **Exit 1** — the run is lost. Notify with the printed problems and stop.
     No substitute (no web search for a blocked SEC or Yahoo).

   It also finishes earlier runs. `recovered` goes in this run's log line. For
   each item under `unfinished`, look at that branch's changes
   (`git diff origin/main...<branch>`), redo what is still worth having as
   part of this run, then
   `python3 scripts/scheduled_run.py resolved --branch <branch>`. Old work
   never stops a new run.
2. **Branch.** `python3 scripts/scheduled_run.py branch` (creates
   `auto/<job>-<date>` from origin/main, or `dry-run/<job>-<date>` in a
   shadow run). Every run branches, quiet or not.
3. **Do the job** per its skill. Use the real date (`date +%F`). Then log the
   outcome: `python3 scripts/scheduled_run.py log --text "<one line>"` appends
   to `tracking/scheduled-run-log.md`. Every run logs and lands (Dom,
   2026-10-12): nothing a run finds is left only in a chat or on this Mac,
   and a missed run shows up as a missing date. Put not-material and
   could-not-verify items in the line, briefly.
3b. **Inbox** (every run, quiet or not — see "Dom's inbox" below). Record
   each new ask, retire stale proposals, rebuild `tracking/needs-dom.md` and
   sync the Notion table. The summary line it prints goes in the log line and
   the notification.
4. **Test.** `python3 -m pytest tests -q`. A quiet run whose only change is its log
   line skips this step (CI still gates the merge). If a test fails, find the
   cause and fix the data this run wrote; a rule-25 failure means run
   `refresh_targets.py`. If it still fails, or the fault is in the code, run
   `land --hold` (a draft PR) but NOT `merge`, notify, release, stop. The next
   run picks the work up from there.
5. **Land.** `python3 scripts/scheduled_run.py land --message "<title>"
   [--body-file <path>]` then `python3 scripts/scheduled_run.py merge`.
   Do not run `git add`, `git commit`, `git push` or `gh pr merge` yourself —
   they are deliberately not pre-approved. `land` stages only `per-stock/`,
   `00-master/` and `tracking/`, refuses if anything else or anything under
   `tracking/live/` is staged, and pushes only this run's branch; `merge`
   waits for CI, squash-merges only this run's PR and brings the main checkout
   up to date when nothing else is using it.
   Pushes retry on their own. If `land` still fails, re-run it once: it
   resumes from the existing commit (it no longer says "nothing to commit").
   If it fails again, leave the branch as it is — the next preflight lands it.
   Then confirm the site deploy: `gh run list --workflow deploy-site.yml --limit 1`.
6. **Report.** Notion page (below), then one notification, then
   `python3 scripts/scheduled_run.py release --job <job>`. Always release the
   lock, on every exit path after preflight exits 0.

## Reporting

- **Notion:** child page under `368b69da11c081968dfdf4e44f6000e0`
  ("AI Supply Chain — 10-Layer Lifecycle Overview") via the Notion connector
  (`notion-search`, `notion-fetch`, `notion-create-pages`; load with
  ToolSearch). Search for the exact title first and update rather than
  duplicate. Titles: `Daily Watch — {date}`, `Weekly News Scan — {date}`,
  `Rating Research — {date}`, `Quarterly Rescore — {date}`. No real dollars, share counts or account
  numbers (rule 29). Only the weekly scan appends to
  `tracking/notion-scan-links.json`.
- **Notification:** `python3 scripts/scheduled_run.py notify --message "<line>"`
  — a plain macOS notification, one line under 200 characters, ending with
  the inbox summary line (`dom_inbox.py summary`), leading with
  what needs Dom ("PLTR re-scored 74→77, enters at rank 14; ticket trades at the next 06:35 run"). Do
  not use the in-app PushNotification tool: it skips delivery when the run's
  own window counts as active (2026-10-13).
- **Quiet daily runs** make no Notion page and no notification, but they
  still land and merge their one log line in `tracking/scheduled-run-log.md`.
  The weekly
  scan reads that file and reports how many daily runs happened.
- If Notion is not connected, still land the work, say so in the
  notification, and put the report in the PR body.

## Dom's inbox (Dom, 2026-11-17)

Everything a run needs Dom for lands in ONE place. Before this, 47 rating
proposals sat a month in `tracking/rating-proposals.md` while reports carried
only a count, and EPS rulings, hold expiries and data fixes lived only in report
prose. Sources (`scripts/dom_inbox.py` reads all three):

- **Rating proposals** — `tracking/rating-proposals.md`, written by
  `apply_ratings.py` for the changes a run may not make.
- **Entry holds** — read from `00-master/entry-holds.json` automatically.
- **Everything else only Dom can settle** — record it as an ask, in the same run
  that finds it. First try to settle it: a data gap with a filing behind it is
  a fix, not an ask.

  ```bash
  python3 scripts/dom_inbox.py ask --kind hold_candidate --ticker LITE --text "Marvell deal signed 11-01 (transformative)" --source "..."
  python3 scripts/dom_inbox.py ask --kind data_fix --ticker AMAT --key rev-cagr --text "3-yr CAGR 3.23% looks wrong" --source "..."
  python3 scripts/dom_inbox.py ask --kind question --ticker AVGO --key r3-backstop --text "..." --source "..."
  ```

  Asking again for the same name and kind updates the open ask, never a
  duplicate. A run closes an ask only when it did the fix the ask names. There are no EPS ruling asks any more: rule 15 writes the
  reported number (amended 2026-11-20).

Step 3b, in order:

```bash
python3 scripts/dom_inbox.py expire      # M1/M2 proposals past 14 days, others past 45, and superseded duplicates
python3 scripts/dom_inbox.py build       # writes tracking/needs-dom.md, prints the summary line
python3 scripts/dom_inbox.py notion-plan # JSON: rows to create / re-prioritise / close
```

Then sync the Notion table **Dom inbox**
(https://app.notion.com/p/41cb69da11c0817284b1cb6eb543c7f0, data source
`41cb69da-11c0-8108-b90f-000b01ecac83`):
- `create` → one `notion-create-pages` call, parent `{"data_source_id": ...}`,
  each row's `properties` exactly as printed.
- `update` → `notion-update-page` setting `Priority` to the printed value.
- `close` → `notion-update-page` setting `State` to `Closed`, unless Dom's
  `Decision` is set (then the applying session sets `Applied`).
- Then `python3 scripts/dom_inbox.py notion-record --created ID=PAGE ... --closed ID ...`
  so the next run knows what exists.

Also count rows where `Decision` is set and `State` is `Open` (decided but not
yet applied) and say so in the notification: "3 of your decisions are waiting
— run /review-inbox". A run never applies a decision: those rows are the
portfolio changes an attended session makes.

If Notion is unreachable, still build `needs-dom.md`, land it, and say "inbox
not synced to Notion" in the notification. Do not record pages that were not
created.

**In the report**, the "Needs you" section lists only what THIS run added,
then the summary line and the table link. Do not restate the whole inbox.
`expire` is the only automatic change to a proposal: it rewrites the Status
line, never a rating, and `/rating-research` re-checks expired proposals on
held and top-25 names.

## Written for Dom

Plain English, decision first. Every number cites its source (rule 1). A gap
is stated as a gap (rule 3). Each report ends with **"Needs you"**: what this
run added to Dom's inbox, then the inbox summary line and a link to the Notion
table. "Nothing" is the normal answer.

## Buys the data check left off

A buy that `ticket_data_check.py` flags waits for the next ticket; the rest of
the ticket still trades. To place it sooner, fix or rule on the flagged data in
an attended session, then regenerate from a fresh reconciliation with
`python3 scripts/generate_trade_ticket.py`. A manual run does not repeat the
data check (only a model event's ticket does), so look at the flag before
regenerating. The ticket sends at the next 06:35 run, or
sooner if Dom runs `python3 scripts/execute_ticket.py --ticket <path> --confirm`
himself.

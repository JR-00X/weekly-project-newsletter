---
name: weekly-project-newsletter
description: Produce a weekly project-status newsletter for a wide stakeholder broadcast, in a dry-corporate register, built from fixed tiles with a generated roadmap strip. Use when the user wants to write, update, or draft a weekly (or recurring) project newsletter, status broadcast, or stakeholder update from project docs (STATUS/ACTIONS/SPENDING/RISKS/DECISIONS). Trigger on "weekly newsletter", "project update newsletter", "stakeholder broadcast", "status newsletter", "update the newsletter", or "draft this week's issue". Also trigger on "run the newsletter self-check", "run the eval", or "check this skill reproduces" to run the implementation QC in eval/.
---

# Weekly project newsletter

Produce one issue of a weekly project newsletter: a one-screen, dry-corporate broadcast to
everyone touching the project, built from independent tiles, with a generated roadmap strip
at the top. The format is fixed and specified in `references/format-contract.md`; the voice
is specified in `references/writing-register.md`. Follow both exactly.

## Before you start, read these (in order)

1. `references/format-contract.md` - audience, cadence, register, the nine tiles, sourcing.
2. `references/writing-register.md` - the dry-corporate voice, with a calibration sentence.
3. `references/learnings-seed.md` - edits-turned-into-rules from prior issues. Read every time.
4. The prior issue if one exists - so this issue reports only the deltas.

## Inputs

The newsletter is generated FROM project docs, it does not invent facts. Expected inputs:

- `STATUS.md` - phase, priorities, blockers, milestone tracker, team snapshot.
- `ACTIONS.md` - completed-this-week and open items with owners and dates.
- `SPENDING.md` - the one-line budget indicator (committed+spent incl. equipment vs envelope).
- `RISKS.md` - open and monitored risks (feeds "On our radar").
- `DECISIONS.md` - new decisions (can surface in "Progress this week").
- `MEETINGS.md` - optional, for upcoming meetings and demos.
- `roadmap.config.json` - milestone dates and statuses for the roadmap strip.

`sample_inputs/` holds a complete fictional example (Project Northwind) plus blank templates.
If the user has no such docs, offer the templates in `sample_inputs/templates/` and help fill them.

## Workflow

Run the issue in this order. The flow is the biggest lever on quality: it front-loads edits.

**1. Interview for the deltas.** Ask the project lead a few targeted questions, each grounded in
the prior issue's forward items (what was "coming up"), so they answer only what changed this
week. An interactive question tool works well. End with one open catch-all ("anything on top?").
If the project docs are already current, read the deltas from them instead of asking.

**2. Assemble the tiles.** Fill each tile in order from the source docs (see the contract):
Masthead+roadmap, In brief, Progress this week, Coming up, Team (optional), By the numbers, On
our radar, Stakeholder actions, Sign-off. Rules that matter most:
- One item lives in one tile only.
- Progress = only things that changed state this week.
- On our radar always carries the real open items. No all-green issue.
- No personal names in the items; the sign-off carries the lead's name. Your STATUS and team
  docs will contain team-member names: keep every one of them out of the tiles. The `eval/`
  rubric check flags likely names in the body if any slip through.
- Budget is one line, incl. equipment, with a health word. Never a finance table.
- Dates are concrete; events are named precisely.

**3. Present the full draft inline BEFORE writing any file.** Show the assembled issue for
correction, flagging any interpretation calls the lead can veto. Fix in the conversation. This
is where edits are caught. Only after the lead is satisfied do you write the file.

**4. Generate the roadmap strip.** Update `roadmap.config.json` from the milestone tracker in
`STATUS.md`, then run:
```
python3 scripts/roadmap_chart.py YYYY-MM-DD --config roadmap.config.json --out charts/
```
The image carries the gantt and a "today" marker, no numeric percentage (deliberate).

**5. Write the issue file.** Copy `references/_TEMPLATE.md` to `YYYY-MM-DD-issue-NN.md`, fill it,
embed the chart from `charts/`.

**6. Run the rubric.** Score the issue against `references/evaluation-rubric.md` (14 checks)
before it goes out. Fix any failure.

**7. Close the loop.** After the lead reviews, record any edits they made as rules in your local
copy of `learnings-seed.md`, and log the edit count in a scorecard. The count should fall over
time; the goal is a zero-edit draft.

## Export to PDF (optional)

The issue is markdown. To send a formatted PDF, open the file in Obsidian and use
Export to PDF, or use any markdown-to-PDF route (Pandoc, a browser print-to-PDF). The
roadmap PNG embeds automatically. See `README.md` for setup.

## Eval / self-check mode

If the user asks to "run the self-check", "run the eval", or "check this skill reproduces the
reference", do not draft an issue. Instead:

1. Run `python3 eval/self_check.py` and report the PASS/FAIL summary.
2. If asked for the full reproduction, perform the cold-start test in `eval/EVAL-METHOD.md`
   (Method 2): read only this skill folder, rebuild the issue from `sample_inputs/project-docs/`
   for reference date 2026-05-15 as issue 01 WITHOUT opening `examples/`, then compare your
   result to `examples/northwind-2026-05-15-issue-01.md` using `eval/EXPECTED-RESULT.md`.
3. Run `python3 eval/rubric_check.py <issue>` on any issue produced.
4. Report pass or the specific gap, referenced to `eval/EXPECTED-RESULT.md`.

## What NOT to do

- Do not introduce a fact that is not in a source doc.
- Do not add a forecast table, sensitivity band, or supplier detail.
- Do not use personal names outside the sign-off.
- Do not use em-dashes, emoji, or marketing superlatives.
- Do not put a numeric percentage on the roadmap image.
- Do not repeat an item across tiles.

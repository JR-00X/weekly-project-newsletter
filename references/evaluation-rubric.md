# Evaluation rubric - run before every issue goes out

A deterministic checklist. Score each item pass/fail. An issue is send-ready when every
mandatory item passes. The same rubric is used by the reproducibility QC (see
`eval/EVAL-METHOD.md`) to score independently-produced issues, so keep it objective.

## Mandatory checks

| # | Check | Pass condition |
|---|-------|----------------|
| R1 | **Traceability** | Every figure and claim traces to a source doc (STATUS / ACTIONS / SPENDING / RISKS / DECISIONS / MEETINGS). No fact appears that is not in an input doc. |
| R2 | **Freshness** | Nothing older than the week appears in *Progress this week*. Progress items changed state this week. |
| R3 | **Length** | One screen; reading time under three minutes. |
| R4 | **Honesty** | At least one real item in *On our radar*. No all-green issue. |
| R5 | **Register** | No em-dashes, no emoji, no marketing superlatives, no finance table. Declarative, present-tense, attributed. |
| R6 | **No names** | No personal names in the reported items. The sign-off (and only the sign-off) carries the project lead's name and title. |
| R7 | **Roadmap** | The roadmap strip is regenerated for the issue date (gantt visual, no numeric percentage on the image). |
| R8 | **One tile per item** | No item repeated across tiles (e.g. not in both *Coming up* and *On our radar*). |

## Structural checks

| # | Check | Pass condition |
|---|-------|----------------|
| S1 | **Tiles present and ordered** | Masthead+roadmap, In brief, Progress this week, Coming up, [Team optional], By the numbers, On our radar, Stakeholder actions, Sign-off - in that order. |
| S2 | **Masthead format** | `PROJECT · Weekly` / `Issue NN · Weekday, ISO week NN · DD Month YYYY` / one-line standfirst. |
| S3 | **In brief self-contained** | Two to four sentences; a reader who stops here knows the project state. |
| S4 | **Progress lead-words** | Three to five items, each a bold lead-word + one line. |
| S5 | **By the numbers** | Four to six metrics including a one-line budget (committed+spent incl. equipment vs envelope + health word). |
| S6 | **Sign-off** | Lead name + title, replies line, next-issue date. No flourish. |

## Scoring for the reproducibility QC

For each independently produced issue, record pass/fail on R1-R8 and S1-S6 (14 items).
Report:
- **Per-issue score:** items passed / 14.
- **Per-criterion pass rate across issues:** how many of the N issues passed each item.
- **Convergence:** which tiles/structure all issues share, and where they diverge.

An item that fails on some issues but not others points to under-specification in the skill,
not to author error; that is the signal the QC is designed to surface.

## What `rubric_check.py` automates

Automated (13 checks): S1-S6, R3, R4, R5, R7, and, machine-assisted, R6 (flags likely personal
names in the body) and R8 (flags a bold-lead item repeated across tiles). R6 and R8 use
heuristics, so confirm a flagged item by eye. Fully manual (2 checks): R1 traceability and R2
freshness, which need the source docs. So a green `rubric_check.py` means the mechanical contract
holds; the drafter still confirms the two source-dependent checks.

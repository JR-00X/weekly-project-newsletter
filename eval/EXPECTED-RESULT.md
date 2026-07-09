# Expected result

What a correct run of each eval check produces. Compare your output to these. If they match,
your copy reproduces the reference; if not, the gap is where they differ.

---

## 1. `python3 eval/self_check.py`

Expected: every check PASS, exit code 0, final line `OVERALL: PASS`.

```
1. Static self-containment
  [PASS] no author/vault leak strings
  [PASS] no em/en dashes in markdown
  [PASS] no absolute paths in scripts/configs
  [PASS] all referenced files present
2. Roadmap determinism
  [PASS] script exit 0 (got 0)
  [PASS] stdout matches expected '37% elapsed, 74/200 days'
  [PASS] PNG produced (>1KB)
3. Structural rubric on the golden issue
    automated: 13/13 passed, 0 failed; 2 manual checks flagged
    verdict: PASS
  [PASS] golden issue passes the mechanical rubric
OVERALL: PASS
```

The roadmap line is deterministic: the shipped `sample_inputs/roadmap.config.json` at reference
date 2026-05-15 is exactly 74 of 200 days elapsed, so the script prints `37% elapsed,
74/200 days`. A different number means the config or the script was changed.

## 2. `python3 eval/rubric_check.py` (golden issue)

Expected: `automated: 13/13 passed, 0 failed; 2 manual checks flagged`, verdict PASS.
R6 (personal names in the body) and R8 (an item repeated across tiles) are machine-assisted: the
checker flags likely names and cross-tile bold-lead repeats and FAILS on them, but a human should
still confirm. The two remaining MANUAL checks (R1 traceability, R2 freshness) need the source
docs and are never auto-passed. On the golden issue all of these hold.

## 3. Method 2 - cold-start reproduction against the golden

The golden issue is `examples/northwind-2026-05-15-issue-01.md`. A faithful reproduction from
`sample_inputs/project-docs/` (reference date 2026-05-15, issue 01) must match on:

**Structure (must match exactly):**
- Masthead: `PROJECT NORTHWIND · Weekly` / `Issue 01 · Friday, ISO week 20 · 15 May 2026` /
  a one-line standfirst about pre-launch closing and execution starting Monday 18 May.
- Roadmap image embedded immediately under the masthead, no numeric percentage on it.
- Tiles in this order: In brief, Progress this week, Coming up, By the numbers, On our radar,
  Stakeholder actions, then the sign-off. (The optional Team tile is dropped this week, as in
  the golden.)
- Sign-off carries the lead's name (A. Morel) and a next-issue date of Friday 22 May.

**Fact-to-tile routing (must match):**
- Progress this week: procurement operational, source mapping complete, NDA signed, tooling
  live, hardware received. Five bold-lead items.
- Coming up: core-team kickoff Monday 18 May; stakeholder kickoff 21 May; next step on source
  mapping; Demo 1 on 26 June.
- By the numbers: kickoff countdown (3 days), Demo 1 countdown (42 days), team count, one-line
  budget `~€12k (equipment setup) out of €180k ... on track`.
- On our radar: IT access provisioning (open, IT); SSO and data-access setup (IT); equipment
  invoice (Finance). At least these open items appear; no all-green issue.
- Stakeholder actions: all recipients hold the week of 26 June for Demo 1; invitations going out.

**What may vary (not a gap):**
- Exact wording of each sentence, as long as the register holds (declarative, attributed, no
  em-dashes, no emoji, no superlatives).
- Order of items within a tile.
- Whether a fact is phrased as one bullet or split, provided Progress stays at 3-5 items.
- The lead's initials rendering (A. Morel / A. MOREL).

**What is a gap (report it):**
- A missing or extra tile, or tiles out of order.
- A personal name in the reported items (anywhere but the sign-off).
- A finance table, a forecast, or a sensitivity band.
- A numeric percentage printed on the roadmap image.
- A fact routed to a different tile than above, or an item repeated across tiles.
- The same divergence appearing across several independent runs (a spec gap, not chance).

## 4. Method 2 - generalisation (fresh project)

There is no golden for a fresh project. Expected: whatever project docs you supply, the issue
still has the tile set and order above, passes `rubric_check.py`, and reads in the same register.
Two or three independent runs should converge on the same tile structure and the same routing of
facts, even though wording differs.

---

## Acceptance summary

| Check | Expected | Gap if |
|-------|----------|--------|
| self_check.py | OVERALL: PASS | any FAIL line |
| rubric_check.py (golden) | 11/11, PASS | any automated FAIL |
| Cold-start vs golden | structure + routing match, wording varies | tile/routing/register differs across runs |
| Cold-start fresh project | converges on the format, rubric passes | structure or register drifts between runs |

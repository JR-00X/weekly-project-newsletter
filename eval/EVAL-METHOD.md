# Evaluation method: verify your copy reproduces the reference

You received this skill as a folder. This eval lets you confirm that your copy, on your Claude
Code, produces the same result as the reference, and shows you where any gap is. It is the
implementation QC for the skill itself.

There are three checks. The first two run automatically from a script. The third uses your
Claude Code agent. Expected outputs are in `EXPECTED-RESULT.md`.

---

## Quick start (automated)

From the skill folder:

```
python3 eval/self_check.py
```

This runs the deterministic checks and prints `OVERALL: PASS` or `FAIL`. On FAIL it names the
gap; compare against `EXPECTED-RESULT.md`.

To QC any issue you produce (yours or the golden example):

```
python3 eval/rubric_check.py path/to/your-issue.md
```

This scores the issue against the mechanical part of the 14-point rubric and flags the four
checks that need a human eye.

---

## The three methods

### Method 1 - Static self-containment (automated)

**Catches:** a hidden dependency on the author's machine that would stop it reproducing.

`self_check.py` greps the folder for author/organisation leaks, absolute paths, and em/en
dashes, and confirms every referenced file is present. Expected: all PASS. If a leak or a
missing file appears, the copy you received is incomplete or was edited.

### Method 2 - Cold-start reproduction (your Claude Code agent)

**Catches:** the spec reads fine but is under-determined, so two people diverge.

Ask your Claude Code:

> "Run the newsletter cold-start reproduction: read only this skill folder, build this week's
> issue from `sample_inputs/project-docs/` for reference date 2026-05-15 as issue 01, do NOT
> open the `examples/` folder, then compare your issue to `examples/northwind-2026-05-15-issue-01.md`."

A faithful copy reconstructs the golden issue's tile structure and routes the same facts to the
same tiles, with wording variation only. `EXPECTED-RESULT.md` lists what must match and what may
vary. Repeat two or three times; the results should converge.

For a generalisation check, point the same request at a different project's docs (a fresh set of
STATUS/ACTIONS/SPENDING/RISKS/DECISIONS). The issue should still land in the format even though
there is no golden to copy.

### Method 3 - Rubric-scored conformance (automated + agent)

**Catches:** an output that looks right but breaks the contract (missing tile, a name in the
body, a table, an item in two tiles).

Run `python3 eval/rubric_check.py <your-issue>.md` on each issue you produce. The mechanical
checks are automated; the four MANUAL checks (traceability, freshness, no-names-in-body,
one-tile-per-item) should be confirmed by your agent or by eye. Expected: all mandatory checks
pass.

---

## Reading the result

- **All three pass:** your copy reproduces the reference. The skill is installed correctly and
  produces conformant issues.
- **Method 1 fails:** the folder is incomplete or altered. Re-copy it. Do not proceed.
- **Method 2 diverges:** note which tile or fact placement differs. If several independent runs
  differ the same way, that is a spec gap worth reporting back, not your error.
- **Method 3 fails on an issue:** the named check tells you exactly what to fix in that issue.

See `EXPECTED-RESULT.md` for the concrete expected outputs of each check.

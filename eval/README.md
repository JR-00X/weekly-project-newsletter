# eval/ - implementation QC for the skill

Run this to confirm your copy of the skill reproduces the reference, and to QC any issue you
produce. Full method in `EVAL-METHOD.md`; expected outputs in `EXPECTED-RESULT.md`.

## Files

- `self_check.py` - automated implementation QC. Runs the static self-containment audit, the
  roadmap-determinism check, and the structural rubric on the golden issue. Prints PASS/FAIL.
- `rubric_check.py` - scores one issue markdown file against the mechanical rubric. Point it at
  your own issue: `python3 eval/rubric_check.py path/to/issue.md`.
- `EVAL-METHOD.md` - the three evaluation methods and how to run them, including the agent-based
  cold-start reproduction.
- `EXPECTED-RESULT.md` - the concrete expected output of each check.

## Two commands

```
python3 eval/self_check.py                       # verify the install reproduces the reference
python3 eval/rubric_check.py <your-issue>.md      # QC an issue you produced
```

## Ask your Claude Code

> "Run the newsletter self-check and the cold-start reproduction, then tell me if there is any
> gap against EXPECTED-RESULT.md."

The agent runs the two scripts, reproduces the golden issue from the spec alone, compares, and
reports pass or gap.

Requires Python 3 and matplotlib (see the top-level `README.md`).

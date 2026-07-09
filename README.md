# Weekly Project Newsletter - a reproducible Claude Code skill

A packaged, self-contained skill that produces a weekly project-status newsletter: a
one-screen, dry-corporate broadcast to everyone touching a project, built from fixed tiles,
with a generated roadmap strip at the top. Hand this folder to anyone on Claude Code and they
produce issues in the same format and voice.

This README lists the technical setup required to reproduce it, how to install and run it, and
where the reproducibility evidence lives.

---

## 1. What is in this folder

```
weekly-project-newsletter/
├── SKILL.md                         # the skill: triggers + the step-by-step workflow
├── README.md                        # this file: setup, install, reproducibility
├── references/
│   ├── format-contract.md           # authoritative format spec: audience, cadence, tiles, sourcing
│   ├── writing-register.md          # the dry-corporate voice, with a calibration sentence
│   ├── _TEMPLATE.md                 # blank issue to copy
│   ├── learnings-seed.md            # edits-turned-into-rules; read before drafting
│   └── evaluation-rubric.md         # 14-point pre-send checklist
├── scripts/
│   └── roadmap_chart.py             # generates the roadmap strip (config-driven)
├── assets/
│   └── roadmap.config.example.json  # milestone config schema, copy and edit
├── sample_inputs/
│   ├── project-docs/                # a complete fictional example project (Northwind)
│   ├── templates/                   # blank STATUS/ACTIONS/SPENDING/RISKS/DECISIONS
│   └── roadmap.config.json          # Northwind milestones
├── examples/
│   ├── northwind-2026-05-15-issue-01.md   # the golden worked issue
│   └── charts/2026-05-15-roadmap.png      # its roadmap strip
└── eval/                             # implementation QC you can run yourself
    ├── self_check.py                 # automated: static audit + roadmap determinism + rubric
    ├── rubric_check.py               # score any issue you produce against the rubric
    ├── EVAL-METHOD.md                # the three methods and how to run them
    ├── EXPECTED-RESULT.md            # what a correct run produces (compare against this)
    └── README.md                     # eval quickstart
```

You can verify your copy reproduces the reference yourself: run `python3 eval/self_check.py`
(see section 6).

---

## 2. Required technical setup

| Component | Requirement | Why |
|-----------|-------------|-----|
| **Claude Code** | Any recent version (CLI, desktop, or IDE). | The skill runs inside Claude Code. Drop this folder in `~/.claude/skills/` (see section 3). |
| **Model** | **Claude Opus 4.8** (or the strongest available Claude model). | The register and tile judgment were developed and validated on Opus-class models. Smaller models drift on the dry-corporate voice. Set the model with `/model` in Claude Code. |
| **Python** | Python 3.9+ | Runs `roadmap_chart.py`. Pure standard library plus matplotlib; cross-platform (macOS, Linux, Windows). |
| **matplotlib** | `pip install matplotlib` (tested on 3.10) | The only Python dependency. Draws the roadmap strip with the Agg backend (no display needed). |
| **Project docs** | `STATUS.md`, `ACTIONS.md`, `SPENDING.md`, `RISKS.md`, `DECISIONS.md` | The newsletter is generated from these. Blank templates and a filled example ship in `sample_inputs/`. |
| **PDF export (optional)** | **Obsidian** (Export to PDF), or Pandoc, or browser print-to-PDF | The issue is markdown. Any markdown-to-PDF route works; Obsidian's Export to PDF is one simple route. The roadmap PNG embeds automatically. |
| **Tone of voice** | `references/writing-register.md` | The dry-corporate register is shipped as an explicit spec, so the voice does not depend on tacit knowledge. This is what makes the output reproducible. |

No network access is required to run the skill. No API keys. The roadmap script writes a PNG
locally.

---

## 3. Install

1. Copy the whole `weekly-project-newsletter/` folder into your Claude Code skills directory:
   ```
   cp -R weekly-project-newsletter ~/.claude/skills/
   ```
   (Or into a project's `.claude/skills/` for project scope.)
2. Install the Python dependency:
   ```
   pip install matplotlib
   ```
3. In Claude Code, set the model to Opus 4.8: `/model`.
4. Verify the skill is visible: it should appear in the skills list, triggered by phrases like
   "update the newsletter" or "draft this week's issue".

## 4. Run

**Quick self-test** (verifies the install reproduces the reference):
```
cd ~/.claude/skills/weekly-project-newsletter
python3 eval/self_check.py
```
This should end with `OVERALL: PASS`. It also confirms the roadmap script prints
`37% elapsed, 74/200 days` for the shipped sample. See section 6.

**A real issue:**
1. Point the skill at your project docs (or fill `sample_inputs/templates/` for your project).
2. In Claude Code: "draft this week's newsletter issue." The skill interviews you for the
   week's deltas, assembles the tiles, and shows the draft inline before writing anything.
3. It updates `roadmap.config.json` from your milestone tracker and runs `roadmap_chart.py`.
4. It writes `YYYY-MM-DD-issue-NN.md`, runs the 14-point rubric, and (optionally) you export to
   PDF from Obsidian.

The roadmap script is cross-platform and fails with a clear message if matplotlib is missing or
a config is malformed. If it cannot find a config, pass `--config roadmap.config.json`.

---

## 5. What makes it reproducible (design choices)

- **The voice is a shipped spec, not tacit taste.** `writing-register.md` carries the rules and
  a calibration sentence. Two people following it write the same publication.
- **The format is a fixed contract.** Nine tiles, a fixed order, one item per tile, an explicit
  sourcing rule. `format-contract.md` is authoritative.
- **The roadmap is deterministic.** Same config + same date in, same PNG out. No hand-drawing.
- **The inputs are structured.** The issue is a function of the project docs; given the same
  docs, the output converges.
- **A rubric gates every issue.** `evaluation-rubric.md` is a 14-point pass/fail check run
  before send.
- **A learning loop closes the gap.** Reviewer edits become rules in `learnings-seed.md`, so the edit count falls over time.

---

## 6. Reproducibility evidence and self-QC

The claim "someone else on Claude Code gets the same result" is tested three ways. You can run the checks yourself: the method ships in `eval/` and is designed to be run by the person testing the skill.

**Run it yourself:**
```
python3 eval/self_check.py                     # verify your copy reproduces the reference
python3 eval/rubric_check.py <your-issue>.md    # QC any issue you produce
```
Compare against `eval/EXPECTED-RESULT.md`. Or ask your Claude Code: "run the newsletter
self-check and cold-start reproduction, and tell me if there is any gap."

The three methods, in short:
1. **Static self-containment audit** (automated) - the skill's dependency graph is closed; it
   references nothing outside this folder and needs nothing from the author's machine.
2. **Cold-start independent reproduction** (agent) - fresh Claude Code agents, each given only
   this skill folder and a brief, produce issues; their outputs are compared for convergence,
   under both a replay condition (same inputs, compare to the golden) and a fresh-project
   condition (new inputs, compare to each other).
3. **Rubric-scored conformance** (automated + agent) - every produced issue is scored against the 14-point rubric; per-criterion pass rates and variance are reported.

Full method in `eval/EVAL-METHOD.md`. This skill was validated with all three methods before
release (a static audit, six independent cold-start reproductions, and rubric-scored
conformance); you can reproduce equivalent evidence yourself with the commands above.

---

## 7. Adapting it to your project

- Replace `sample_inputs/project-docs/` with your own `STATUS/ACTIONS/SPENDING/RISKS/DECISIONS`
  (start from `sample_inputs/templates/`).
- Copy `assets/roadmap.config.example.json` to `roadmap.config.json` and set your milestones.
- Change the wordmark, the project name, and the sign-off name in `_TEMPLATE.md`.
- Everything else (tiles, register, rubric, loop) stays as is. That is the point.

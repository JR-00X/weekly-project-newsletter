#!/usr/bin/env python3
"""
self_check.py - automated implementation QC for the weekly-project-newsletter skill.

Run this after installing the skill to confirm the copy you received reproduces the reference
behaviour. It runs the deterministic parts of the evaluation (see EVAL-METHOD.md) and reports
PASS / FAIL per check against the expected result (see EXPECTED-RESULT.md).

What it checks:
  1. Static self-containment - no author/vault leaks, no absolute paths, no em/en dashes,
     all referenced files present.
  2. Roadmap determinism - the chart script produces the exact expected stdout and a PNG,
     from the shipped sample config. Same input -> same output.
  3. Structural rubric on the golden issue - the shipped example passes the mechanical rubric.

What it does NOT check (needs a Claude Code agent, see EVAL-METHOD.md Method 2):
  - Cold-start reproduction convergence. Ask your Claude Code to "run the newsletter cold-start
    reproduction" to exercise that; this script covers everything that can run without an LLM.

Usage:   python3 eval/self_check.py
Exit code: 0 if all automated checks pass, 1 otherwise.
"""
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
RESET = "\033[0m"; GRN = "\033[32m"; RED = "\033[31m"; BOLD = "\033[1m"

# Generic portability markers: private paths and machine/vault-specific locations that would
# stop the skill reproducing elsewhere. Organisation-specific content is the author's concern
# and is audited separately (see the export's QC report); the shipped check stays generic so it
# is useful to any team and carries no one's private terms.
LEAK_PATTERNS = [
    r"/users/[a-z]", r"/home/[a-z]", r"c:\\users", r"\.claude/projects", r"/memory/",
]

EXPECTED_CHART_STDOUT = "37% elapsed, 74/200 days"

REFERENCED = [
    "SKILL.md", "README.md",
    "references/format-contract.md", "references/writing-register.md",
    "references/_TEMPLATE.md", "references/learnings-seed.md",
    "references/evaluation-rubric.md",
    "scripts/roadmap_chart.py", "assets/roadmap.config.example.json",
    "sample_inputs/roadmap.config.json",
    "examples/northwind-2026-05-15-issue-01.md",
    "examples/charts/2026-05-15-roadmap.png",
]


def line(tag, msg):
    c = GRN if tag == "PASS" else RED
    print(f"  [{c}{tag}{RESET}] {msg}")
    return tag == "PASS"


def md_files():
    for dp, _, fns in os.walk(ROOT):
        for fn in fns:
            if fn.endswith(".md"):
                yield os.path.join(dp, fn)


def check_static():
    print(f"{BOLD}1. Static self-containment{RESET}")
    ok = True
    # leaks
    leaks = []
    for p in md_files():
        t = open(p, encoding="utf-8").read().lower()
        for pat in LEAK_PATTERNS:
            if re.search(pat, t):
                leaks.append((os.path.relpath(p, ROOT), pat))
    ok &= line("PASS" if not leaks else "FAIL",
               "no author/vault leak strings" + ("" if not leaks else f" (found {leaks[:3]})"))
    # dashes
    dashy = [os.path.relpath(p, ROOT) for p in md_files()
             if ("—" in open(p, encoding="utf-8").read() or "–" in open(p, encoding="utf-8").read())]
    ok &= line("PASS" if not dashy else "FAIL",
               "no em/en dashes in markdown" + ("" if not dashy else f" (in {dashy[:3]})"))
    # absolute paths in runtime scripts/configs (the eval/ harness is excluded: it carries
    # path patterns as detection literals, not as machine-specific paths)
    absbad = []
    for dp, _, fns in os.walk(ROOT):
        if os.path.abspath(dp).startswith(os.path.join(ROOT, "eval")):
            continue
        for fn in fns:
            if fn.endswith((".py", ".json")):
                p = os.path.join(dp, fn)
                for m in re.finditer(r"(/Users/|/home/|C:\\\\)", open(p, encoding="utf-8").read()):
                    absbad.append(os.path.relpath(p, ROOT))
    ok &= line("PASS" if not absbad else "FAIL",
               "no absolute paths in scripts/configs" + ("" if not absbad else f" ({set(absbad)})"))
    # referenced files
    missing = [f for f in REFERENCED if not os.path.exists(os.path.join(ROOT, f))]
    ok &= line("PASS" if not missing else "FAIL",
               "all referenced files present" + ("" if not missing else f" (missing {missing})"))
    return ok


def check_chart():
    print(f"{BOLD}2. Roadmap determinism{RESET}")
    ok = True
    with tempfile.TemporaryDirectory() as tmp:
        cfg = os.path.join(ROOT, "sample_inputs", "roadmap.config.json")
        try:
            out = subprocess.run(
                [sys.executable, os.path.join(ROOT, "scripts", "roadmap_chart.py"),
                 "2026-05-15", "--config", cfg, "--out", tmp],
                capture_output=True, text=True, timeout=120)
        except Exception as e:
            return line("FAIL", f"roadmap script failed to run: {e}")
        stdout = out.stdout.strip()
        ok &= line("PASS" if out.returncode == 0 else "FAIL", f"script exit 0 (got {out.returncode})")
        ok &= line("PASS" if EXPECTED_CHART_STDOUT in stdout else "FAIL",
                   f"stdout matches expected '{EXPECTED_CHART_STDOUT}'"
                   + ("" if EXPECTED_CHART_STDOUT in stdout else f" (got '{stdout}')"))
        png = os.path.join(tmp, "2026-05-15-roadmap.png")
        exists = os.path.exists(png) and os.path.getsize(png) > 1000
        ok &= line("PASS" if exists else "FAIL", "PNG produced (>1KB)")
    return ok


def check_rubric():
    print(f"{BOLD}3. Structural rubric on the golden issue{RESET}")
    r = subprocess.run(
        [sys.executable, os.path.join(HERE, "rubric_check.py")],
        capture_output=True, text=True)
    passed = r.returncode == 0
    # surface the summary line
    for ln in r.stdout.splitlines():
        if "automated:" in ln or "verdict" in ln:
            print("   ", ln.strip())
    return line("PASS" if passed else "FAIL", "golden issue passes the mechanical rubric")


def main():
    print(f"{BOLD}weekly-project-newsletter :: self-check{RESET}")
    print(f"root: {ROOT}\n")
    results = [check_static(), print() or check_chart(), print() or check_rubric()]
    allok = all(results)
    print(f"\n{BOLD}OVERALL: {(GRN+'PASS'+RESET) if allok else (RED+'FAIL'+RESET)}{BOLD}{RESET}")
    if allok:
        print("The installed skill reproduces the reference behaviour on all automated checks.")
        print("For the agent-based cold-start reproduction, see EVAL-METHOD.md (Method 2).")
    else:
        print("Gap detected. See EXPECTED-RESULT.md for what each check should produce.")
    sys.exit(0 if allok else 1)


if __name__ == "__main__":
    main()
